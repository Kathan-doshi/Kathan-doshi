"""
OCR Engine for Yui AI Companion
Handles Optical Character Recognition for screen and image text extraction.
"""

import pytesseract
import cv2
import numpy as np
import logging
import mss
import threading
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import re

class OCREngine:
    """Manages OCR operations for screen and image text extraction"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # OCR configuration
        self.tesseract_config = '--oem 3 --psm 6'  # Default config
        
        # Screen monitoring
        self.screen_monitor = None
        self.monitoring_active = False
        self.monitor_thread = None
        
        # Text change detection
        self.previous_screen_text = ""
        self.text_change_callback = None
        
        # Error detection patterns
        self.error_patterns = [
            r'error',
            r'exception',
            r'failed',
            r'cannot',
            r'unable',
            r'invalid',
            r'not found',
            r'access denied',
            r'permission denied',
            r'timeout',
            r'connection refused'
        ]
        
        self._verify_tesseract()
        self._initialize_screen_capture()
    
    def _verify_tesseract(self) -> None:
        """Verify Tesseract installation"""
        try:
            version = pytesseract.get_tesseract_version()
            self.logger.info(f"Tesseract OCR version: {version}")
        except Exception as e:
            self.logger.error(f"Tesseract not found or not working: {e}")
            self.logger.info("Please install Tesseract OCR: https://github.com/tesseract-ocr/tesseract")
    
    def _initialize_screen_capture(self) -> None:
        """Initialize screen capture for monitoring"""
        try:
            self.screen_monitor = mss.mss()
            self.logger.info("Screen capture initialized")
        except Exception as e:
            self.logger.error(f"Error initializing screen capture: {e}")
    
    def extract_text_from_image(self, image: np.ndarray, 
                               preprocess: bool = True,
                               config: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract text from an image using OCR
        
        Args:
            image: Input image as numpy array
            preprocess: Whether to preprocess image for better OCR
            config: Custom Tesseract configuration
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Preprocess image if requested
            if preprocess:
                processed_image = self._preprocess_image(image)
            else:
                processed_image = image
            
            # Use custom config or default
            ocr_config = config or self.tesseract_config
            
            # Extract text
            text = pytesseract.image_to_string(processed_image, config=ocr_config)
            
            # Get detailed data
            data = pytesseract.image_to_data(processed_image, output_type=pytesseract.Output.DICT, config=ocr_config)
            
            # Extract bounding boxes for text regions
            text_regions = self._extract_text_regions(data)
            
            # Analyze text content
            analysis = self._analyze_text_content(text)
            
            return {
                'text': text.strip(),
                'confidence': self._calculate_average_confidence(data),
                'text_regions': text_regions,
                'word_count': len(text.split()),
                'analysis': analysis,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error extracting text from image: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'text_regions': [],
                'word_count': 0,
                'analysis': {},
                'error': str(e)
            }
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR results"""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (3, 3), 0)
            
            # Apply threshold to get binary image
            _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Morphological operations to clean up the image
            kernel = np.ones((1, 1), np.uint8)
            processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            processed = cv2.morphologyEx(processed, cv2.MORPH_OPEN, kernel)
            
            return processed
            
        except Exception as e:
            self.logger.error(f"Error preprocessing image: {e}")
            return image
    
    def _extract_text_regions(self, data: Dict) -> List[Dict[str, Any]]:
        """Extract text regions with bounding boxes from OCR data"""
        regions = []
        
        try:
            n_boxes = len(data['level'])
            for i in range(n_boxes):
                if int(data['conf'][i]) > 30:  # Confidence threshold
                    text = data['text'][i].strip()
                    if text:  # Only include non-empty text
                        regions.append({
                            'text': text,
                            'confidence': int(data['conf'][i]),
                            'bbox': {
                                'x': int(data['left'][i]),
                                'y': int(data['top'][i]),
                                'width': int(data['width'][i]),
                                'height': int(data['height'][i])
                            }
                        })
            
            return regions
            
        except Exception as e:
            self.logger.error(f"Error extracting text regions: {e}")
            return []
    
    def _calculate_average_confidence(self, data: Dict) -> float:
        """Calculate average confidence from OCR data"""
        try:
            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
            return sum(confidences) / len(confidences) if confidences else 0.0
        except Exception as e:
            self.logger.error(f"Error calculating confidence: {e}")
            return 0.0
    
    def _analyze_text_content(self, text: str) -> Dict[str, Any]:
        """Analyze text content for patterns and information"""
        analysis = {
            'has_errors': False,
            'error_keywords': [],
            'has_urls': False,
            'urls': [],
            'has_emails': False,
            'emails': [],
            'has_numbers': False,
            'numbers': [],
            'language_detected': 'unknown'
        }
        
        try:
            text_lower = text.lower()
            
            # Check for error patterns
            for pattern in self.error_patterns:
                if re.search(pattern, text_lower):
                    analysis['has_errors'] = True
                    analysis['error_keywords'].append(pattern)
            
            # Extract URLs
            url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
            urls = re.findall(url_pattern, text)
            if urls:
                analysis['has_urls'] = True
                analysis['urls'] = urls
            
            # Extract email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, text)
            if emails:
                analysis['has_emails'] = True
                analysis['emails'] = emails
            
            # Extract numbers
            number_pattern = r'\b\d+(?:\.\d+)?\b'
            numbers = re.findall(number_pattern, text)
            if numbers:
                analysis['has_numbers'] = True
                analysis['numbers'] = numbers[:10]  # Limit to first 10 numbers
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing text content: {e}")
            return analysis
    
    def capture_screen_text(self, monitor_number: int = 1, 
                          region: Optional[Tuple[int, int, int, int]] = None) -> Dict[str, Any]:
        """
        Capture and extract text from screen
        
        Args:
            monitor_number: Monitor to capture (1 = primary)
            region: Specific region to capture (x, y, width, height)
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            if not self.screen_monitor:
                return {'text': '', 'error': 'Screen capture not available'}
            
            # Define capture region
            if region:
                capture_region = {
                    'left': region[0],
                    'top': region[1],
                    'width': region[2],
                    'height': region[3]
                }
            else:
                # Capture entire monitor
                capture_region = self.screen_monitor.monitors[monitor_number]
            
            # Capture screenshot
            screenshot = self.screen_monitor.grab(capture_region)
            
            # Convert to numpy array
            img_array = np.array(screenshot)
            
            # Convert BGRA to BGR (remove alpha channel)
            if img_array.shape[2] == 4:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
            
            # Extract text
            result = self.extract_text_from_image(img_array)
            result['screen_region'] = capture_region
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error capturing screen text: {e}")
            return {'text': '', 'error': str(e)}
    
    def start_screen_monitoring(self, check_interval: float = 2.0) -> None:
        """Start monitoring screen for text changes"""
        if self.monitoring_active:
            return
        
        try:
            self.monitoring_active = True
            self.monitor_thread = threading.Thread(
                target=self._screen_monitoring_loop,
                args=(check_interval,),
                daemon=True
            )
            self.monitor_thread.start()
            
            self.logger.info("Screen text monitoring started")
            
        except Exception as e:
            self.logger.error(f"Error starting screen monitoring: {e}")
            self.monitoring_active = False
    
    def stop_screen_monitoring(self) -> None:
        """Stop screen text monitoring"""
        self.monitoring_active = False
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        
        self.logger.info("Screen text monitoring stopped")
    
    def _screen_monitoring_loop(self, check_interval: float) -> None:
        """Main screen monitoring loop"""
        while self.monitoring_active:
            try:
                # Capture current screen text
                result = self.capture_screen_text()
                current_text = result.get('text', '')
                
                # Check for significant changes
                if self._text_changed_significantly(current_text):
                    self.previous_screen_text = current_text
                    
                    # Check for errors
                    if result.get('analysis', {}).get('has_errors', False):
                        self._handle_error_detection(result)
                    
                    # Call change callback if set
                    if self.text_change_callback:
                        try:
                            self.text_change_callback(result)
                        except Exception as e:
                            self.logger.error(f"Error in text change callback: {e}")
                
                time.sleep(check_interval)
                
            except Exception as e:
                self.logger.error(f"Error in screen monitoring loop: {e}")
                time.sleep(check_interval * 2)  # Wait longer on error
    
    def _text_changed_significantly(self, current_text: str) -> bool:
        """Check if text has changed significantly"""
        if not self.previous_screen_text:
            return len(current_text.strip()) > 10  # Initial text must be substantial
        
        # Calculate similarity (simple approach)
        prev_words = set(self.previous_screen_text.lower().split())
        curr_words = set(current_text.lower().split())
        
        if not prev_words and not curr_words:
            return False
        
        if not prev_words or not curr_words:
            return True
        
        # Jaccard similarity
        intersection = len(prev_words.intersection(curr_words))
        union = len(prev_words.union(curr_words))
        similarity = intersection / union if union > 0 else 0
        
        # Consider it changed if similarity is less than 80%
        return similarity < 0.8
    
    def _handle_error_detection(self, ocr_result: Dict[str, Any]) -> None:
        """Handle detected error messages on screen"""
        try:
            error_keywords = ocr_result.get('analysis', {}).get('error_keywords', [])
            text = ocr_result.get('text', '')
            
            self.logger.warning(f"Error detected on screen: {error_keywords}")
            
            # You could extend this to notify Yui's main system
            # For now, just log the detection
            
        except Exception as e:
            self.logger.error(f"Error handling error detection: {e}")
    
    def set_text_change_callback(self, callback: callable) -> None:
        """Set callback for text change detection"""
        self.text_change_callback = callback
    
    def extract_text_from_region(self, x: int, y: int, width: int, height: int) -> Dict[str, Any]:
        """Extract text from a specific screen region"""
        return self.capture_screen_text(region=(x, y, width, height))
    
    def find_text_on_screen(self, search_text: str, case_sensitive: bool = False) -> List[Dict[str, Any]]:
        """Find specific text on screen and return its locations"""
        try:
            # Capture screen text with regions
            result = self.capture_screen_text()
            text_regions = result.get('text_regions', [])
            
            matches = []
            search_term = search_text if case_sensitive else search_text.lower()
            
            for region in text_regions:
                region_text = region['text'] if case_sensitive else region['text'].lower()
                
                if search_term in region_text:
                    matches.append({
                        'text': region['text'],
                        'bbox': region['bbox'],
                        'confidence': region['confidence']
                    })
            
            return matches
            
        except Exception as e:
            self.logger.error(f"Error finding text on screen: {e}")
            return []
    
    def get_screen_info(self) -> Dict[str, Any]:
        """Get information about available screens"""
        try:
            if not self.screen_monitor:
                return {'available': False}
            
            monitors = self.screen_monitor.monitors
            
            return {
                'available': True,
                'monitor_count': len(monitors) - 1,  # Exclude the "All in One" monitor
                'monitors': [
                    {
                        'index': i,
                        'width': monitor['width'],
                        'height': monitor['height'],
                        'left': monitor['left'],
                        'top': monitor['top']
                    }
                    for i, monitor in enumerate(monitors[1:], 1)  # Skip the first "All in One"
                ],
                'monitoring_active': self.monitoring_active
            }
            
        except Exception as e:
            self.logger.error(f"Error getting screen info: {e}")
            return {'available': False, 'error': str(e)}
    
    def cleanup(self) -> None:
        """Clean up OCR engine resources"""
        self.stop_screen_monitoring()
        
        if self.screen_monitor:
            self.screen_monitor.close()
        
        self.logger.info("OCR Engine cleaned up")