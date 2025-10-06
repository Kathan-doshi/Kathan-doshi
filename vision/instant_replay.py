"""
Instant Replay for Yui AI Companion
Maintains a rolling buffer of screen recordings for "What was that?" queries.
"""

import cv2
import numpy as np
import threading
import time
import logging
from collections import deque
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
import tempfile
import os

class InstantReplay:
    """Manages instant replay functionality with rolling screen buffer"""
    
    def __init__(self, config_manager, webcam_manager, ocr_engine):
        self.config = config_manager
        self.webcam = webcam_manager
        self.ocr = ocr_engine
        self.logger = logging.getLogger(__name__)
        
        # Configuration
        self.buffer_duration = self.config.get('system.screen_recording.buffer_duration', 10)  # seconds
        self.fps = self.config.get('system.screen_recording.fps', 5)  # frames per second
        self.enabled = self.config.get('system.screen_recording.enabled', True)
        
        # Rolling buffer for frames
        self.max_frames = self.buffer_duration * self.fps
        self.frame_buffer = deque(maxlen=self.max_frames)
        
        # Recording thread
        self.recording_active = False
        self.recording_thread = None
        
        # Event detection
        self.event_callbacks: List[Callable] = []
        self.last_significant_event = None
        
        # Screen capture
        try:
            import mss
            self.screen_capture = mss.mss()
        except ImportError:
            self.logger.warning("mss not available - screen recording disabled")
            self.screen_capture = None
            self.enabled = False
        
        if self.enabled and self.screen_capture:
            self._start_recording()
    
    def _start_recording(self) -> None:
        """Start the rolling screen recording"""
        try:
            self.recording_active = True
            self.recording_thread = threading.Thread(target=self._recording_loop, daemon=True)
            self.recording_thread.start()
            self.logger.info("Instant replay recording started")
        except Exception as e:
            self.logger.error(f"Error starting instant replay: {e}")
            self.enabled = False
    
    def _recording_loop(self) -> None:
        """Main recording loop"""
        frame_interval = 1.0 / self.fps
        
        while self.recording_active and self.screen_capture:
            try:
                start_time = time.time()
                
                # Capture screen
                screenshot = self.screen_capture.grab(self.screen_capture.monitors[1])  # Primary monitor
                
                # Convert to numpy array
                frame = np.array(screenshot)
                
                # Convert BGRA to BGR
                if frame.shape[2] == 4:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                
                # Add timestamp
                timestamp = datetime.now()
                
                # Store frame with metadata
                frame_data = {
                    'frame': frame,
                    'timestamp': timestamp,
                    'frame_number': len(self.frame_buffer)
                }
                
                # Add to buffer (automatically removes oldest if at max capacity)
                self.frame_buffer.append(frame_data)
                
                # Analyze frame for events
                self._analyze_frame_for_events(frame_data)
                
                # Control frame rate
                elapsed = time.time() - start_time
                sleep_time = max(0, frame_interval - elapsed)
                time.sleep(sleep_time)
                
            except Exception as e:
                self.logger.error(f"Error in recording loop: {e}")
                time.sleep(1)
    
    def _analyze_frame_for_events(self, frame_data: Dict[str, Any]) -> None:
        """Analyze frame for significant events"""
        try:
            frame = frame_data['frame']
            timestamp = frame_data['timestamp']
            
            # Check for rapid changes (potential events)
            if len(self.frame_buffer) >= 2:
                previous_frame = self.frame_buffer[-2]['frame']
                
                # Calculate frame difference
                diff = cv2.absdiff(
                    cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY),
                    cv2.cvtColor(previous_frame, cv2.COLOR_BGR2GRAY)
                )
                
                # Calculate change percentage
                change_pixels = np.sum(diff > 30)  # Threshold for significant change
                total_pixels = diff.size
                change_percentage = (change_pixels / total_pixels) * 100
                
                # Detect significant events
                if change_percentage > 15:  # Significant change threshold
                    event = {
                        'type': 'significant_change',
                        'timestamp': timestamp,
                        'change_percentage': change_percentage,
                        'frame_index': len(self.frame_buffer) - 1
                    }
                    
                    self._record_event(event)
                
                # Check for error dialogs using OCR
                if change_percentage > 5:  # Any noticeable change
                    self._check_for_error_dialogs(frame, timestamp)
            
        except Exception as e:
            self.logger.error(f"Error analyzing frame for events: {e}")
    
    def _check_for_error_dialogs(self, frame: np.ndarray, timestamp: datetime) -> None:
        """Check for error dialogs or pop-ups"""
        try:
            # Extract text from frame
            from .ocr_engine import OCREngine
            
            # Create a temporary OCR engine if needed
            ocr_result = self.ocr.extract_text_from_image(frame, preprocess=True)
            
            if ocr_result.get('analysis', {}).get('has_errors', False):
                event = {
                    'type': 'error_dialog',
                    'timestamp': timestamp,
                    'text': ocr_result.get('text', ''),
                    'error_keywords': ocr_result.get('analysis', {}).get('error_keywords', []),
                    'frame_index': len(self.frame_buffer) - 1
                }
                
                self._record_event(event)
            
        except Exception as e:
            self.logger.error(f"Error checking for error dialogs: {e}")
    
    def _record_event(self, event: Dict[str, Any]) -> None:
        """Record a significant event"""
        try:
            self.last_significant_event = event
            
            # Notify callbacks
            for callback in self.event_callbacks:
                try:
                    callback(event)
                except Exception as e:
                    self.logger.error(f"Error in event callback: {e}")
            
            self.logger.info(f"Recorded event: {event['type']} at {event['timestamp']}")
            
        except Exception as e:
            self.logger.error(f"Error recording event: {e}")
    
    def get_recent_events(self, seconds: int = 10) -> List[Dict[str, Any]]:
        """Get events from the last N seconds"""
        try:
            cutoff_time = datetime.now() - timedelta(seconds=seconds)
            
            # For now, just return the last significant event if it's recent
            if (self.last_significant_event and 
                self.last_significant_event['timestamp'] > cutoff_time):
                return [self.last_significant_event]
            
            return []
            
        except Exception as e:
            self.logger.error(f"Error getting recent events: {e}")
            return []
    
    def analyze_what_happened(self, seconds_back: int = 10) -> Dict[str, Any]:
        """Analyze what happened in the last N seconds"""
        try:
            if not self.frame_buffer:
                return {
                    'success': False,
                    'message': "No screen recording data available."
                }
            
            # Calculate how many frames to analyze
            frames_to_analyze = min(seconds_back * self.fps, len(self.frame_buffer))
            
            if frames_to_analyze == 0:
                return {
                    'success': False,
                    'message': "Not enough recording data available."
                }
            
            # Get frames from the specified time period
            recent_frames = list(self.frame_buffer)[-frames_to_analyze:]
            
            # Analyze the sequence
            analysis = self._analyze_frame_sequence(recent_frames)
            
            # Get recent events
            recent_events = self.get_recent_events(seconds_back)
            
            # Generate summary
            summary = self._generate_activity_summary(analysis, recent_events)
            
            return {
                'success': True,
                'summary': summary,
                'analysis': analysis,
                'events': recent_events,
                'frames_analyzed': len(recent_frames),
                'time_period': f"{seconds_back} seconds"
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing what happened: {e}")
            return {
                'success': False,
                'message': f"Error analyzing recent activity: {str(e)}"
            }
    
    def _analyze_frame_sequence(self, frames: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze a sequence of frames for patterns"""
        try:
            if len(frames) < 2:
                return {'changes': [], 'activity_level': 'none'}
            
            changes = []
            total_change = 0
            
            for i in range(1, len(frames)):
                current_frame = frames[i]['frame']
                previous_frame = frames[i-1]['frame']
                
                # Calculate change between consecutive frames
                diff = cv2.absdiff(
                    cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY),
                    cv2.cvtColor(previous_frame, cv2.COLOR_BGR2GRAY)
                )
                
                change_pixels = np.sum(diff > 30)
                total_pixels = diff.size
                change_percentage = (change_pixels / total_pixels) * 100
                
                total_change += change_percentage
                
                if change_percentage > 10:  # Significant change
                    changes.append({
                        'frame_index': i,
                        'timestamp': frames[i]['timestamp'],
                        'change_percentage': change_percentage
                    })
            
            # Determine activity level
            avg_change = total_change / (len(frames) - 1)
            
            if avg_change < 1:
                activity_level = 'very low'
            elif avg_change < 5:
                activity_level = 'low'
            elif avg_change < 15:
                activity_level = 'moderate'
            elif avg_change < 30:
                activity_level = 'high'
            else:
                activity_level = 'very high'
            
            return {
                'changes': changes,
                'activity_level': activity_level,
                'average_change': avg_change,
                'total_frames': len(frames)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing frame sequence: {e}")
            return {'changes': [], 'activity_level': 'unknown'}
    
    def _generate_activity_summary(self, analysis: Dict[str, Any], events: List[Dict[str, Any]]) -> str:
        """Generate a natural language summary of recent activity"""
        try:
            summary_parts = []
            
            # Activity level
            activity_level = analysis.get('activity_level', 'unknown')
            
            if activity_level == 'very low':
                summary_parts.append("There was very little activity on your screen")
            elif activity_level == 'low':
                summary_parts.append("There was minimal activity on your screen")
            elif activity_level == 'moderate':
                summary_parts.append("There was some activity on your screen")
            elif activity_level == 'high':
                summary_parts.append("There was quite a bit of activity on your screen")
            elif activity_level == 'very high':
                summary_parts.append("There was a lot of rapid activity on your screen")
            
            # Changes
            changes = analysis.get('changes', [])
            if changes:
                if len(changes) == 1:
                    summary_parts.append("with one significant change")
                else:
                    summary_parts.append(f"with {len(changes)} significant changes")
            
            # Events
            if events:
                for event in events:
                    if event['type'] == 'error_dialog':
                        summary_parts.append("I detected what appeared to be an error message")
                    elif event['type'] == 'significant_change':
                        summary_parts.append("There was a notable change in the display")
            
            # Default message if nothing significant
            if not summary_parts:
                summary_parts.append("I didn't detect any significant activity")
            
            return ". ".join(summary_parts) + "."
            
        except Exception as e:
            self.logger.error(f"Error generating activity summary: {e}")
            return "I had trouble analyzing the recent screen activity."
    
    def save_replay_video(self, seconds_back: int = 10, filename: Optional[str] = None) -> Optional[str]:
        """Save recent frames as a video file"""
        try:
            if not self.frame_buffer:
                return None
            
            frames_to_save = min(seconds_back * self.fps, len(self.frame_buffer))
            if frames_to_save == 0:
                return None
            
            # Get frames
            frames = list(self.frame_buffer)[-frames_to_save:]
            
            # Create filename if not provided
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"replay_{timestamp}.mp4"
            
            # Ensure filename has correct extension
            if not filename.endswith('.mp4'):
                filename += '.mp4'
            
            # Get frame dimensions
            height, width = frames[0]['frame'].shape[:2]
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(filename, fourcc, self.fps, (width, height))
            
            # Write frames
            for frame_data in frames:
                out.write(frame_data['frame'])
            
            out.release()
            
            self.logger.info(f"Saved replay video: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"Error saving replay video: {e}")
            return None
    
    def add_event_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Add a callback for event notifications"""
        self.event_callbacks.append(callback)
    
    def get_buffer_status(self) -> Dict[str, Any]:
        """Get status of the recording buffer"""
        try:
            if not self.enabled:
                return {'enabled': False, 'reason': 'Instant replay disabled'}
            
            buffer_size = len(self.frame_buffer)
            buffer_duration_actual = buffer_size / self.fps if self.fps > 0 else 0
            
            oldest_timestamp = None
            newest_timestamp = None
            
            if self.frame_buffer:
                oldest_timestamp = self.frame_buffer[0]['timestamp'].isoformat()
                newest_timestamp = self.frame_buffer[-1]['timestamp'].isoformat()
            
            return {
                'enabled': True,
                'buffer_size': buffer_size,
                'max_buffer_size': self.max_frames,
                'buffer_duration_seconds': buffer_duration_actual,
                'configured_duration': self.buffer_duration,
                'fps': self.fps,
                'oldest_frame': oldest_timestamp,
                'newest_frame': newest_timestamp,
                'recording_active': self.recording_active
            }
            
        except Exception as e:
            self.logger.error(f"Error getting buffer status: {e}")
            return {'enabled': False, 'error': str(e)}
    
    def cleanup(self) -> None:
        """Clean up instant replay resources"""
        try:
            self.recording_active = False
            
            if self.recording_thread:
                self.recording_thread.join(timeout=2)
            
            if self.screen_capture:
                self.screen_capture.close()
            
            self.frame_buffer.clear()
            
            self.logger.info("Instant replay cleaned up")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up instant replay: {e}")