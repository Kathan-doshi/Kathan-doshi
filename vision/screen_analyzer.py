"""
Screen Analyzer
OCR, screen recording, and visual context analysis
"""
import cv2
import numpy as np
from PIL import Image
import pytesseract
from typing import Optional, Dict, List
from pathlib import Path
from collections import deque
from datetime import datetime
import threading
import time


class ScreenAnalyzer:
    """
    Analyzes screen content using OCR and maintains a rolling buffer
    Implements "Instant Replay" feature and context-aware scanning
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.buffer_seconds = self.config.get('vision.screen_buffer_seconds', 10)
        self.fps = self.config.get('vision.fps', 2)
        
        # Screen buffer (rolling 10-second buffer)
        self.buffer_size = self.buffer_seconds * self.fps
        self.screen_buffer = deque(maxlen=self.buffer_size)
        
        # Buffer recording state
        self.is_recording_buffer = False
        self.buffer_thread = None
        
        # Ensure screen buffer directory exists
        self.buffer_dir = Path("data/screen_buffer")
        self.buffer_dir.mkdir(parents=True, exist_ok=True)
    
    def capture_screenshot(self) -> Optional[np.ndarray]:
        """
        Capture current screenshot
        
        Returns:
            Screenshot as numpy array
        """
        try:
            import pyautogui
            screenshot = pyautogui.screenshot()
            # Convert PIL Image to numpy array
            return np.array(screenshot)
        except Exception as e:
            print(f"Error capturing screenshot: {e}")
            return None
    
    def extract_text(self, image: Optional[np.ndarray] = None, region: Optional[tuple] = None) -> str:
        """
        Extract text from screenshot using OCR
        
        Args:
            image: Optional image array (captures new screenshot if not provided)
            region: Optional region to scan (x, y, width, height)
        
        Returns:
            Extracted text
        """
        if image is None:
            image = self.capture_screenshot()
        
        if image is None:
            return ""
        
        try:
            # Convert to PIL Image for pytesseract
            pil_image = Image.fromarray(image)
            
            # Crop to region if specified
            if region:
                x, y, width, height = region
                pil_image = pil_image.crop((x, y, x + width, y + height))
            
            # Extract text
            text = pytesseract.image_to_string(pil_image)
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting text: {e}")
            return ""
    
    def detect_text_regions(self, image: Optional[np.ndarray] = None) -> List[Dict]:
        """
        Detect regions containing text
        
        Args:
            image: Optional image array
        
        Returns:
            List of text regions with bounding boxes and text
        """
        if image is None:
            image = self.capture_screenshot()
        
        if image is None:
            return []
        
        try:
            # Convert to PIL Image
            pil_image = Image.fromarray(image)
            
            # Get detailed OCR data
            data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT)
            
            regions = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                # Filter out empty detections
                if int(data['conf'][i]) > 60 and data['text'][i].strip():
                    regions.append({
                        'text': data['text'][i],
                        'confidence': data['conf'][i],
                        'x': data['left'][i],
                        'y': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i]
                    })
            
            return regions
        except Exception as e:
            print(f"Error detecting text regions: {e}")
            return []
    
    def scan_for_errors(self) -> Optional[Dict]:
        """
        Context-aware scan for error messages or pop-ups
        Looks for common error indicators
        
        Returns:
            Error information if detected, None otherwise
        """
        screenshot = self.capture_screenshot()
        if screenshot is None:
            return None
        
        # Extract all text
        text = self.extract_text(screenshot)
        text_lower = text.lower()
        
        # Common error indicators
        error_keywords = ['error', 'exception', 'failed', 'warning', 'critical', 'fatal']
        
        for keyword in error_keywords:
            if keyword in text_lower:
                # Find the context around the error
                lines = text.split('\n')
                error_lines = [line for line in lines if keyword in line.lower()]
                
                return {
                    'type': 'error_detected',
                    'keyword': keyword,
                    'messages': error_lines[:5],  # First 5 error lines
                    'full_text': text,
                    'timestamp': datetime.now().isoformat()
                }
        
        return None
    
    # === Instant Replay Feature ===
    
    def start_buffer_recording(self) -> bool:
        """
        Start recording screen to rolling buffer
        Maintains last 10 seconds of screen activity
        """
        if self.is_recording_buffer:
            return False
        
        self.is_recording_buffer = True
        self.buffer_thread = threading.Thread(target=self._buffer_recording_loop, daemon=True)
        self.buffer_thread.start()
        
        return True
    
    def stop_buffer_recording(self) -> None:
        """Stop recording screen buffer"""
        self.is_recording_buffer = False
        if self.buffer_thread:
            self.buffer_thread.join(timeout=2)
    
    def _buffer_recording_loop(self) -> None:
        """Internal loop for buffer recording"""
        interval = 1.0 / self.fps
        
        while self.is_recording_buffer:
            try:
                screenshot = self.capture_screenshot()
                if screenshot is not None:
                    # Add to buffer with timestamp
                    self.screen_buffer.append({
                        'frame': screenshot,
                        'timestamp': datetime.now().isoformat()
                    })
                
                time.sleep(interval)
            except Exception as e:
                print(f"Buffer recording error: {e}")
    
    def get_instant_replay(self, seconds: Optional[int] = None) -> List[Dict]:
        """
        Get the last N seconds from the screen buffer
        
        Args:
            seconds: Number of seconds to retrieve (default: all buffer)
        
        Returns:
            List of frame dictionaries with timestamps
        """
        if seconds is None:
            return list(self.screen_buffer)
        
        # Calculate how many frames to return
        frame_count = seconds * self.fps
        return list(self.screen_buffer)[-frame_count:]
    
    def analyze_instant_replay(self, query: str = "what happened") -> Dict:
        """
        Analyze the instant replay buffer to find relevant events
        
        Args:
            query: What to look for (e.g., "what was that pop-up")
        
        Returns:
            Analysis results
        """
        frames = list(self.screen_buffer)
        
        if not frames:
            return {
                'found': False,
                'message': 'No screen buffer available'
            }
        
        results = []
        
        # Analyze each frame for changes or text
        query_lower = query.lower()
        
        for i, frame_data in enumerate(frames):
            frame = frame_data['frame']
            timestamp = frame_data['timestamp']
            
            # Extract text from frame
            text = self.extract_text(frame)
            
            # Check if text matches query
            if query_lower in text.lower() or 'pop' in query_lower or 'error' in query_lower:
                # Look for error messages or pop-ups
                if any(keyword in text.lower() for keyword in ['error', 'warning', 'alert', 'notification']):
                    results.append({
                        'frame_index': i,
                        'timestamp': timestamp,
                        'text': text,
                        'type': 'potential_match'
                    })
        
        if results:
            return {
                'found': True,
                'matches': results,
                'message': f'Found {len(results)} potential matches'
            }
        else:
            return {
                'found': False,
                'message': 'No matching events found in buffer',
                'buffer_duration': f'{len(frames) / self.fps:.1f} seconds'
            }
    
    def save_buffer_to_video(self, filename: Optional[str] = None) -> Optional[str]:
        """
        Save current buffer to video file
        
        Args:
            filename: Optional output filename
        
        Returns:
            Path to saved video or None if error
        """
        frames = list(self.screen_buffer)
        
        if not frames:
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = self.buffer_dir / f"replay_{timestamp}.mp4"
        
        try:
            # Get frame dimensions
            height, width = frames[0]['frame'].shape[:2]
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(filename), fourcc, self.fps, (width, height))
            
            # Write frames
            for frame_data in frames:
                # Convert RGB to BGR for OpenCV
                frame_bgr = cv2.cvtColor(frame_data['frame'], cv2.COLOR_RGB2BGR)
                out.write(frame_bgr)
            
            out.release()
            
            return str(filename)
        except Exception as e:
            print(f"Error saving buffer to video: {e}")
            return None
    
    # === Advanced Analysis ===
    
    def detect_changes(self, threshold: float = 0.1) -> bool:
        """
        Detect if significant changes occurred on screen
        
        Args:
            threshold: Sensitivity threshold (0-1)
        
        Returns:
            True if significant change detected
        """
        if len(self.screen_buffer) < 2:
            return False
        
        try:
            # Compare last two frames
            frame1 = self.screen_buffer[-2]['frame']
            frame2 = self.screen_buffer[-1]['frame']
            
            # Convert to grayscale
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_RGB2GRAY)
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_RGB2GRAY)
            
            # Calculate difference
            diff = cv2.absdiff(gray1, gray2)
            
            # Calculate percentage of changed pixels
            changed_pixels = np.sum(diff > 30)
            total_pixels = diff.size
            change_ratio = changed_pixels / total_pixels
            
            return change_ratio > threshold
        except Exception as e:
            print(f"Error detecting changes: {e}")
            return False
    
    def get_screen_context(self) -> Dict:
        """
        Get comprehensive context about current screen state
        
        Returns:
            Dictionary with screen context information
        """
        screenshot = self.capture_screenshot()
        
        if screenshot is None:
            return {'available': False}
        
        # Extract text
        text = self.extract_text(screenshot)
        
        # Detect text regions
        regions = self.detect_text_regions(screenshot)
        
        # Check for errors
        error_info = self.scan_for_errors()
        
        return {
            'available': True,
            'text_content': text[:500],  # First 500 chars
            'text_regions_count': len(regions),
            'has_error': error_info is not None,
            'error_info': error_info,
            'timestamp': datetime.now().isoformat()
        }
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.stop_buffer_recording()
