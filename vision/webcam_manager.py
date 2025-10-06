"""
Webcam Manager for Yui AI Companion

Handles webcam input, frame capture, and camera management.
Provides real-time video feed for visual analysis.
"""

import asyncio
import logging
import threading
import time
from typing import Optional, Dict, Any, Tuple, List

import cv2
import numpy as np

class WebcamManager:
    """
    Webcam Manager for camera input handling

    Manages webcam capture, frame processing, and video feed.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Webcam_Manager")

        # Camera configuration
        self.device_id = config["vision"]["webcam"]["device_id"]
        self.resolution = config["vision"]["webcam"]["resolution"]
        self.fps = config["vision"]["webcam"]["fps"]

        # Camera state
        self.camera = None
        self.is_running = False
        self.current_frame = None
        self.frame_timestamp = None

        # Frame buffer for instant replay
        self.frame_buffer = []
        self.buffer_size = config["vision"]["screen_capture"]["buffer_seconds"] * self.fps

        # Background capture thread
        self.capture_thread = None
        self.stop_capture = False

        # Initialize camera
        self._initialize_camera()

    def _initialize_camera(self) -> bool:
        """
        Initialize the webcam

        Returns:
            True if camera initialized successfully
        """
        try:
            self.camera = cv2.VideoCapture(self.device_id)

            if not self.camera.isOpened():
                self.logger.error(f"Failed to open camera device {self.device_id}")
                return False

            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)

            # Test camera by reading a frame
            ret, frame = self.camera.read()
            if ret:
                self.current_frame = frame
                self.frame_timestamp = time.time()
                self.logger.info(f"Camera initialized successfully: {self.resolution[0]}x{self.resolution[1]} @ {self.fps}fps")
                return True
            else:
                self.logger.error("Failed to read initial frame from camera")
                return False

        except Exception as e:
            self.logger.error(f"Error initializing camera: {e}")
            return False

    def start_capture(self) -> bool:
        """
        Start continuous frame capture

        Returns:
            True if capture started successfully
        """
        try:
            if self.is_running:
                self.logger.warning("Camera capture already running")
                return True

            if not self.camera or not self.camera.isOpened():
                if not self._initialize_camera():
                    return False

            self.is_running = True
            self.stop_capture = False

            # Start capture thread
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()

            self.logger.info("Camera capture started")
            return True

        except Exception as e:
            self.logger.error(f"Error starting camera capture: {e}")
            return False

    def stop_capture(self):
        """Stop continuous frame capture"""
        try:
            if not self.is_running:
                return

            self.stop_capture = True
            self.is_running = False

            # Wait for capture thread to finish
            if self.capture_thread and self.capture_thread.is_alive():
                self.capture_thread.join(timeout=2.0)

            self.logger.info("Camera capture stopped")

        except Exception as e:
            self.logger.error(f"Error stopping camera capture: {e}")

    def _capture_loop(self):
        """Main capture loop running in background thread"""
        try:
            while not self.stop_capture:
                if self.camera and self.camera.isOpened():
                    ret, frame = self.camera.read()

                    if ret:
                        # Update current frame
                        self.current_frame = frame.copy()
                        self.frame_timestamp = time.time()

                        # Add to frame buffer for instant replay
                        self._add_to_buffer(frame)

                        # Small delay to control frame rate
                        time.sleep(1.0 / self.fps)
                    else:
                        self.logger.warning("Failed to capture frame")
                        time.sleep(0.1)
                else:
                    self.logger.error("Camera not available")
                    break

        except Exception as e:
            self.logger.error(f"Error in capture loop: {e}")
        finally:
            self.is_running = False

    def _add_to_buffer(self, frame: np.ndarray):
        """Add frame to buffer for instant replay"""
        # Add frame to buffer
        self.frame_buffer.append(frame.copy())

        # Maintain buffer size
        if len(self.frame_buffer) > self.buffer_size:
            self.frame_buffer.pop(0)

    def get_current_frame(self) -> Optional[np.ndarray]:
        """
        Get the current frame

        Returns:
            Current frame as numpy array or None if not available
        """
        if self.current_frame is not None:
            return self.current_frame.copy()
        return None

    def get_frame_at_time(self, seconds_ago: float) -> Optional[np.ndarray]:
        """
        Get a frame from the buffer at a specific time

        Args:
            seconds_ago: How many seconds ago to look (0 = current frame)

        Returns:
            Frame from buffer or None if not available
        """
        try:
            if not self.frame_buffer:
                return None

            # Calculate frame index
            frames_ago = int(seconds_ago * self.fps)

            if frames_ago < len(self.frame_buffer):
                index = len(self.frame_buffer) - 1 - frames_ago
                if index >= 0:
                    return self.frame_buffer[index].copy()

            return None

        except Exception as e:
            self.logger.error(f"Error getting frame at time: {e}")
            return None

    def capture_photo(self) -> Optional[str]:
        """
        Capture a high-quality photo

        Returns:
            Path to saved photo file or None if failed
        """
        try:
            import tempfile
            import os

            frame = self.get_current_frame()
            if frame is None:
                self.logger.error("No frame available for photo capture")
                return None

            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_file:
                photo_path = temp_file.name

            # Save frame as high-quality JPEG
            cv2.imwrite(photo_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])

            self.logger.info(f"Photo captured: {photo_path}")
            return photo_path

        except Exception as e:
            self.logger.error(f"Error capturing photo: {e}")
            return None

    def record_video(self, duration_seconds: float, output_path: str) -> bool:
        """
        Record video for specified duration

        Args:
            duration_seconds: Recording duration
            output_path: Path to save video file

        Returns:
            True if recording successful
        """
        try:
            if not self.is_running:
                self.logger.error("Camera not running")
                return False

            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # Video writer setup
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(
                output_path,
                fourcc,
                self.fps,
                self.resolution
            )

            if not out.isOpened():
                self.logger.error("Failed to open video writer")
                return False

            start_time = time.time()
            frames_recorded = 0

            while time.time() - start_time < duration_seconds:
                frame = self.get_current_frame()
                if frame is not None:
                    out.write(frame)
                    frames_recorded += 1
                time.sleep(1.0 / self.fps)

            out.release()

            self.logger.info(f"Video recorded: {output_path} ({frames_recorded} frames)")
            return True

        except Exception as e:
            self.logger.error(f"Error recording video: {e}")
            return False

    def get_camera_info(self) -> Dict[str, Any]:
        """
        Get information about the camera

        Returns:
            Camera information dictionary
        """
        try:
            if not self.camera:
                return {"error": "Camera not initialized"}

            info = {
                "device_id": self.device_id,
                "resolution": self.resolution,
                "fps": self.fps,
                "is_running": self.is_running,
                "frame_count": len(self.frame_buffer),
                "backend": self.camera.getBackendName(),
                "properties": {
                    "width": int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    "height": int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                    "fps": self.camera.get(cv2.CAP_PROP_FPS),
                    "brightness": self.camera.get(cv2.CAP_PROP_BRIGHTNESS),
                    "contrast": self.camera.get(cv2.CAP_PROP_CONTRAST),
                    "saturation": self.camera.get(cv2.CAP_PROP_SATURATION),
                    "hue": self.camera.get(cv2.CAP_PROP_HUE)
                }
            }

            return info

        except Exception as e:
            self.logger.error(f"Error getting camera info: {e}")
            return {"error": str(e)}

    def set_camera_property(self, property_name: str, value: float) -> bool:
        """
        Set a camera property

        Args:
            property_name: Name of property to set
            value: New value for property

        Returns:
            True if successful
        """
        try:
            property_map = {
                "brightness": cv2.CAP_PROP_BRIGHTNESS,
                "contrast": cv2.CAP_PROP_CONTRAST,
                "saturation": cv2.CAP_PROP_SATURATION,
                "hue": cv2.CAP_PROP_HUE,
                "gain": cv2.CAP_PROP_GAIN,
                "exposure": cv2.CAP_PROP_EXPOSURE
            }

            if property_name in property_map:
                self.camera.set(property_map[property_name], value)
                self.logger.info(f"Set {property_name} to {value}")
                return True

            return False

        except Exception as e:
            self.logger.error(f"Error setting camera property: {e}")
            return False

    def detect_faces(self) -> List[Dict[str, Any]]:
        """
        Detect faces in current frame

        Returns:
            List of face detection results
        """
        try:
            frame = self.get_current_frame()
            if frame is None:
                return []

            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Load face cascade classifier (you'd need to have this file)
            face_cascade_path = "assets/models/haarcascade_frontalface_default.xml"

            if not os.path.exists(face_cascade_path):
                self.logger.warning("Face cascade file not found")
                return []

            face_cascade = cv2.CascadeClassifier(face_cascade_path)

            # Detect faces
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            # Convert to list of dictionaries
            face_list = []
            for (x, y, w, h) in faces:
                face_list.append({
                    "x": int(x),
                    "y": int(y),
                    "width": int(w),
                    "height": int(h),
                    "confidence": 1.0,  # Placeholder
                    "timestamp": time.time()
                })

            return face_list

        except Exception as e:
            self.logger.error(f"Error detecting faces: {e}")
            return []

    def get_motion_level(self) -> float:
        """
        Get motion level in current frame compared to previous

        Returns:
            Motion level (0.0 = no motion, 1.0 = high motion)
        """
        try:
            current_frame = self.get_current_frame()
            if current_frame is None or len(self.frame_buffer) < 2:
                return 0.0

            # Compare current frame with previous frame
            prev_frame = self.frame_buffer[-2] if len(self.frame_buffer) >= 2 else current_frame

            # Convert to grayscale
            current_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
            prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)

            # Calculate absolute difference
            frame_diff = cv2.absdiff(current_gray, prev_gray)

            # Calculate motion level as percentage of changed pixels
            changed_pixels = np.sum(frame_diff > 25)  # Threshold for change
            total_pixels = frame_diff.size

            motion_level = changed_pixels / total_pixels

            return min(motion_level, 1.0)

        except Exception as e:
            self.logger.error(f"Error calculating motion level: {e}")
            return 0.0

    def list_available_cameras(self) -> List[Dict[str, Any]]:
        """
        List all available camera devices

        Returns:
            List of available camera information
        """
        cameras = []

        # Test first 10 camera indices
        for i in range(10):
            try:
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    # Get camera properties
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

                    cameras.append({
                        "device_id": i,
                        "resolution": (width, height),
                        "backend": cap.getBackendName()
                    })

                    cap.release()

            except Exception as e:
                self.logger.debug(f"Error testing camera {i}: {e}")
                continue

        return cameras

    def switch_camera(self, device_id: int) -> bool:
        """
        Switch to a different camera device

        Args:
            device_id: New camera device ID

        Returns:
            True if switch successful
        """
        try:
            # Stop current capture
            was_running = self.is_running
            if was_running:
                self.stop_capture()

            # Release current camera
            if self.camera:
                self.camera.release()

            # Set new device ID
            self.device_id = device_id

            # Initialize new camera
            if self._initialize_camera():
                # Restart capture if it was running
                if was_running:
                    self.start_capture()

                self.logger.info(f"Switched to camera device {device_id}")
                return True
            else:
                self.logger.error(f"Failed to initialize camera device {device_id}")
                return False

        except Exception as e:
            self.logger.error(f"Error switching camera: {e}")
            return False

    def release(self):
        """Release camera resources"""
        try:
            self.stop_capture()

            if self.camera:
                self.camera.release()

            self.current_frame = None
            self.frame_buffer.clear()

            self.logger.info("Camera resources released")

        except Exception as e:
            self.logger.error(f"Error releasing camera: {e}")

    def __enter__(self):
        """Context manager entry"""
        self.start_capture()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()