"""
Webcam Manager
Handles webcam access and facial expression analysis
"""
import cv2
import numpy as np
from typing import Optional, Dict, Tuple
from pathlib import Path


class WebcamManager:
    """
    Manages webcam access and facial analysis
    Provides emotion detection from facial expressions
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.camera_index = self.config.get('vision.camera_index', 0)
        self.camera = None
        
        # Load face detection cascade
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Emotion detection (simplified - in production use trained model)
        self.emotions = ['neutral', 'happy', 'sad', 'angry', 'surprised']
    
    def open_camera(self) -> bool:
        """Open the webcam"""
        try:
            self.camera = cv2.VideoCapture(self.camera_index)
            if not self.camera.isOpened():
                print("Failed to open camera")
                return False
            return True
        except Exception as e:
            print(f"Error opening camera: {e}")
            return False
    
    def close_camera(self) -> None:
        """Close the webcam"""
        if self.camera:
            self.camera.release()
            self.camera = None
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture a single frame from webcam
        
        Returns:
            Frame as numpy array or None if error
        """
        if not self.camera or not self.camera.isOpened():
            if not self.open_camera():
                return None
        
        try:
            ret, frame = self.camera.read()
            if ret:
                return frame
            return None
        except Exception as e:
            print(f"Error capturing frame: {e}")
            return None
    
    def detect_faces(self, frame: np.ndarray) -> list:
        """
        Detect faces in frame
        
        Args:
            frame: Image frame
        
        Returns:
            List of face rectangles (x, y, w, h)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        return faces
    
    def analyze_facial_expression(self, frame: Optional[np.ndarray] = None) -> Dict:
        """
        Analyze facial expression from frame
        
        Args:
            frame: Optional frame (will capture new one if not provided)
        
        Returns:
            Dictionary with emotion scores and detected faces
        """
        if frame is None:
            frame = self.capture_frame()
        
        if frame is None:
            return {'emotions': {'neutral': 1.0}, 'faces_detected': 0}
        
        # Detect faces
        faces = self.detect_faces(frame)
        
        if len(faces) == 0:
            return {'emotions': {'neutral': 1.0}, 'faces_detected': 0}
        
        # For now, use simple heuristics
        # In production, use a trained facial expression recognition model
        # like FER (Facial Expression Recognition) or emotion-detection models
        
        # Get the largest face (assumed to be the primary user)
        largest_face = max(faces, key=lambda f: f[2] * f[3])
        x, y, w, h = largest_face
        
        # Extract face region
        face_roi = frame[y:y+h, x:x+w]
        
        # Simple emotion estimation based on brightness and contrast
        # This is a placeholder - replace with real emotion detection
        emotion_scores = self._simple_emotion_estimation(face_roi)
        
        return {
            'emotions': emotion_scores,
            'faces_detected': len(faces),
            'primary_face_location': {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)}
        }
    
    def _simple_emotion_estimation(self, face_roi: np.ndarray) -> Dict[str, float]:
        """
        Simple emotion estimation (placeholder)
        Replace with trained model for production
        """
        # This is a very basic placeholder
        # Real implementation would use models like:
        # - FER (Facial Expression Recognition)
        # - DeepFace
        # - Or custom trained CNN
        
        # For now, return neutral
        return {'neutral': 1.0}
    
    def is_user_present(self) -> bool:
        """
        Check if user is present in front of camera
        
        Returns:
            True if at least one face is detected
        """
        frame = self.capture_frame()
        if frame is None:
            return False
        
        faces = self.detect_faces(frame)
        return len(faces) > 0
    
    def save_snapshot(self, filename: Optional[str] = None) -> Optional[str]:
        """
        Save a snapshot from the webcam
        
        Args:
            filename: Optional filename (auto-generated if not provided)
        
        Returns:
            Path to saved image or None if error
        """
        frame = self.capture_frame()
        if frame is None:
            return None
        
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"snapshot_{timestamp}.jpg"
        
        try:
            cv2.imwrite(filename, frame)
            return filename
        except Exception as e:
            print(f"Error saving snapshot: {e}")
            return None
    
    def start_face_recognition(self) -> bool:
        """
        Start continuous face recognition for speaker identification
        This would be used in conversation mode to identify the primary user
        """
        # Placeholder for face recognition system
        # In production, implement using:
        # - face_recognition library
        # - Or train a custom face recognition model
        print("Face recognition system not yet implemented")
        return False
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.close_camera()
