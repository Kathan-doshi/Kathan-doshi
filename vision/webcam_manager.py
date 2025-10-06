"""
Webcam Manager for Yui AI Companion
Handles webcam initialization, frame capture, and video streaming.
"""

import cv2
import logging
import threading
import time
import queue
import numpy as np
from typing import Optional, Callable, Dict, Any, Tuple
from datetime import datetime

class WebcamManager:
    """Manages webcam operations and frame capture"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # Webcam configuration
        self.device_index = self.config.get('system.webcam_device', 0)
        self.frame_width = 640
        self.frame_height = 480
        self.fps = 30
        
        # Webcam objects
        self.camera = None
        self.is_active = False
        
        # Frame capture
        self.current_frame = None
        self.frame_queue = queue.Queue(maxsize=10)
        self.capture_thread = None
        
        # Callbacks
        self.frame_callback: Optional[Callable] = None
        
        # Frame processing
        self.last_frame_time = 0
        self.frame_count = 0
        
        self._initialize_camera()
    
    def _initialize_camera(self) -> None:
        """Initialize the webcam"""
        try:
            self.camera = cv2.VideoCapture(self.device_index)
            
            if not self.camera.isOpened():
                self.logger.error(f"Could not open webcam device {self.device_index}")
                return
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Test capture
            ret, frame = self.camera.read()
            if ret:
                self.logger.info(f"Webcam initialized successfully: {frame.shape}")
                self.current_frame = frame
            else:
                self.logger.error("Failed to capture test frame from webcam")
                self.camera.release()
                self.camera = None
                
        except Exception as e:
            self.logger.error(f"Error initializing webcam: {e}")
            self.camera = None
    
    def start_capture(self) -> bool:
        """Start continuous frame capture"""
        if not self.camera or self.is_active:
            return False
        
        try:
            self.is_active = True
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            
            self.logger.info("Webcam capture started")
            return True
            
        except Exception as e:
            self.logger.error(f"Error starting webcam capture: {e}")
            self.is_active = False
            return False
    
    def stop_capture(self) -> None:
        """Stop frame capture"""
        if not self.is_active:
            return
        
        self.is_active = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        
        self.logger.info("Webcam capture stopped")
    
    def _capture_loop(self) -> None:
        """Main frame capture loop"""
        while self.is_active and self.camera:
            try:
                ret, frame = self.camera.read()
                
                if not ret:
                    self.logger.warning("Failed to capture frame")
                    time.sleep(0.1)
                    continue
                
                # Update current frame
                self.current_frame = frame.copy()
                self.frame_count += 1
                self.last_frame_time = time.time()
                
                # Add to queue (non-blocking)
                try:
                    self.frame_queue.put_nowait(frame.copy())
                except queue.Full:
                    # Remove oldest frame and add new one
                    try:
                        self.frame_queue.get_nowait()
                        self.frame_queue.put_nowait(frame.copy())
                    except queue.Empty:
                        pass
                
                # Call frame callback if set
                if self.frame_callback:
                    try:
                        self.frame_callback(frame.copy())
                    except Exception as e:
                        self.logger.error(f"Error in frame callback: {e}")
                
                # Control frame rate
                time.sleep(1.0 / self.fps)
                
            except Exception as e:
                self.logger.error(f"Error in capture loop: {e}")
                time.sleep(0.5)
    
    def get_current_frame(self) -> Optional[np.ndarray]:
        """Get the most recent frame"""
        return self.current_frame.copy() if self.current_frame is not None else None
    
    def get_frame_from_queue(self, timeout: float = 1.0) -> Optional[np.ndarray]:
        """Get a frame from the capture queue"""
        try:
            return self.frame_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def capture_single_frame(self) -> Optional[np.ndarray]:
        """Capture a single frame (for one-time use)"""
        if not self.camera:
            return None
        
        try:
            ret, frame = self.camera.read()
            return frame if ret else None
        except Exception as e:
            self.logger.error(f"Error capturing single frame: {e}")
            return None
    
    def save_frame(self, frame: np.ndarray, filename: str) -> bool:
        """Save a frame to file"""
        try:
            success = cv2.imwrite(filename, frame)
            if success:
                self.logger.info(f"Frame saved to {filename}")
            else:
                self.logger.error(f"Failed to save frame to {filename}")
            return success
        except Exception as e:
            self.logger.error(f"Error saving frame: {e}")
            return False
    
    def set_frame_callback(self, callback: Callable[[np.ndarray], None]) -> None:
        """Set callback function for new frames"""
        self.frame_callback = callback
    
    def detect_faces(self, frame: Optional[np.ndarray] = None) -> List[Tuple[int, int, int, int]]:
        """Detect faces in frame using OpenCV"""
        if frame is None:
            frame = self.get_current_frame()
        
        if frame is None:
            return []
        
        try:
            # Load face cascade (you may need to adjust the path)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            return [(int(x), int(y), int(w), int(h)) for x, y, w, h in faces]
            
        except Exception as e:
            self.logger.error(f"Error detecting faces: {e}")
            return []
    
    def detect_motion(self, threshold: float = 0.1) -> Dict[str, Any]:
        """Detect motion between frames"""
        if not hasattr(self, 'previous_frame') or self.previous_frame is None:
            self.previous_frame = self.get_current_frame()
            return {'motion_detected': False, 'motion_level': 0.0}
        
        current_frame = self.get_current_frame()
        if current_frame is None:
            return {'motion_detected': False, 'motion_level': 0.0}
        
        try:
            # Convert frames to grayscale
            prev_gray = cv2.cvtColor(self.previous_frame, cv2.COLOR_BGR2GRAY)
            curr_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
            
            # Calculate frame difference
            frame_diff = cv2.absdiff(prev_gray, curr_gray)
            
            # Calculate motion level
            motion_level = np.mean(frame_diff) / 255.0
            
            # Update previous frame
            self.previous_frame = current_frame.copy()
            
            return {
                'motion_detected': motion_level > threshold,
                'motion_level': motion_level,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error detecting motion: {e}")
            return {'motion_detected': False, 'motion_level': 0.0}
    
    def adjust_camera_settings(self, brightness: Optional[float] = None,
                             contrast: Optional[float] = None,
                             saturation: Optional[float] = None) -> bool:
        """Adjust camera settings"""
        if not self.camera:
            return False
        
        try:
            if brightness is not None:
                self.camera.set(cv2.CAP_PROP_BRIGHTNESS, brightness)
            
            if contrast is not None:
                self.camera.set(cv2.CAP_PROP_CONTRAST, contrast)
            
            if saturation is not None:
                self.camera.set(cv2.CAP_PROP_SATURATION, saturation)
            
            self.logger.info("Camera settings adjusted")
            return True
            
        except Exception as e:
            self.logger.error(f"Error adjusting camera settings: {e}")
            return False
    
    def get_camera_info(self) -> Dict[str, Any]:
        """Get camera information and current settings"""
        if not self.camera:
            return {'available': False}
        
        try:
            info = {
                'available': True,
                'device_index': self.device_index,
                'frame_width': int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'frame_height': int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'fps': self.camera.get(cv2.CAP_PROP_FPS),
                'brightness': self.camera.get(cv2.CAP_PROP_BRIGHTNESS),
                'contrast': self.camera.get(cv2.CAP_PROP_CONTRAST),
                'saturation': self.camera.get(cv2.CAP_PROP_SATURATION),
                'is_active': self.is_active,
                'frame_count': self.frame_count,
                'last_frame_time': self.last_frame_time
            }
            
            return info
            
        except Exception as e:
            self.logger.error(f"Error getting camera info: {e}")
            return {'available': False, 'error': str(e)}
    
    def list_available_cameras(self) -> List[Dict[str, Any]]:
        """List all available camera devices"""
        available_cameras = []
        
        # Test camera indices 0-10
        for i in range(11):
            try:
                test_camera = cv2.VideoCapture(i)
                if test_camera.isOpened():
                    # Try to capture a frame to verify it's working
                    ret, _ = test_camera.read()
                    if ret:
                        available_cameras.append({
                            'index': i,
                            'name': f'Camera {i}',
                            'working': True
                        })
                    else:
                        available_cameras.append({
                            'index': i,
                            'name': f'Camera {i}',
                            'working': False
                        })
                test_camera.release()
            except Exception:
                continue
        
        return available_cameras
    
    def switch_camera(self, device_index: int) -> bool:
        """Switch to a different camera device"""
        try:
            # Stop current capture
            was_active = self.is_active
            if was_active:
                self.stop_capture()
            
            # Release current camera
            if self.camera:
                self.camera.release()
            
            # Initialize new camera
            self.device_index = device_index
            self._initialize_camera()
            
            if self.camera and was_active:
                self.start_capture()
            
            # Update config
            self.config.set('system.webcam_device', device_index)
            
            self.logger.info(f"Switched to camera device {device_index}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error switching camera: {e}")
            return False
    
    def cleanup(self) -> None:
        """Clean up webcam resources"""
        self.stop_capture()
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.logger.info("Webcam Manager cleaned up")