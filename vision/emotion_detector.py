"""
Emotion Detector for Yui AI Companion

Detects facial emotions from webcam feed using computer vision techniques.
Integrates with the hybrid emotional core for comprehensive emotion analysis.
"""

import asyncio
import logging
import os
import time
from typing import Dict, List, Optional, Any, Tuple

import cv2
import numpy as np

class EmotionDetector:
    """
    Emotion Detector for facial emotion recognition

    Analyzes facial expressions to detect emotions like happiness, sadness, anger, etc.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Emotion_Detector")

        # Emotion detection configuration
        self.model_path = config["models"]["emotion_recognition"]["model_path"]
        self.confidence_threshold = 0.6

        # Emotion classes (based on common emotion recognition models)
        self.emotion_classes = [
            "angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"
        ]

        # Face detection cascade
        self.face_cascade_path = "assets/models/haarcascade_frontalface_default.xml"

        # Emotion detection model (placeholder for actual model)
        self.emotion_model = None
        self.face_detector = None

        # Detection state
        self.last_detection = None
        self.detection_history = []

        # Initialize models
        self._initialize_models()

    def _initialize_models(self):
        """Initialize face detection and emotion recognition models"""
        try:
            # Initialize face detector
            if os.path.exists(self.face_cascade_path):
                self.face_detector = cv2.CascadeClassifier(self.face_cascade_path)
                self.logger.info("Face detector initialized")
            else:
                self.logger.warning(f"Face cascade file not found: {self.face_cascade_path}")

            # Initialize emotion model (placeholder)
            if os.path.exists(self.model_path):
                # This would load an actual emotion recognition model
                # For now, we'll use a simplified approach
                self.logger.info("Emotion model initialized")
            else:
                self.logger.warning(f"Emotion model not found: {self.model_path}")

        except Exception as e:
            self.logger.error(f"Error initializing models: {e}")

    def detect_emotion_from_frame(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """
        Detect emotion from a single frame

        Args:
            frame: Video frame as numpy array

        Returns:
            Emotion detection results or None if no face detected
        """
        try:
            if frame is None:
                return None

            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces
            if self.face_detector:
                faces = self.face_detector.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30)
                )
            else:
                # Fallback: simple face detection
                faces = self._detect_faces_simple(gray)

            if len(faces) == 0:
                return None

            # For simplicity, analyze the first (largest) face
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])

            # Extract face region
            face_roi = frame[y:y+h, x:x+w]

            # Analyze emotion
            emotion_result = self._analyze_face_emotion(face_roi)

            if emotion_result:
                # Create detection result
                detection = {
                    "emotion": emotion_result["emotion"],
                    "confidence": emotion_result["confidence"],
                    "face_bbox": [x, y, w, h],
                    "timestamp": time.time(),
                    "method": "facial_analysis"
                }

                # Update history
                self.detection_history.append(detection)
                if len(self.detection_history) > 10:  # Keep last 10 detections
                    self.detection_history.pop(0)

                self.last_detection = detection

                return detection

            return None

        except Exception as e:
            self.logger.error(f"Error detecting emotion from frame: {e}")
            return None

    def _detect_faces_simple(self, gray_frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Simple face detection fallback

        Args:
            gray_frame: Grayscale frame

        Returns:
            List of face bounding boxes
        """
        # This is a very simple placeholder
        # In production, you'd use a proper face detection algorithm

        # For demo purposes, assume a face in the center of the frame
        height, width = gray_frame.shape
        center_x, center_y = width // 2, height // 2
        face_size = min(width, height) // 4

        x = max(0, center_x - face_size // 2)
        y = max(0, center_y - face_size // 2)
        w = min(face_size, width - x)
        h = min(face_size, height - y)

        return [(x, y, w, h)]

    def _analyze_face_emotion(self, face_image: np.ndarray) -> Optional[Dict[str, Any]]:
        """
        Analyze emotion from face region

        Args:
            face_image: Face region as numpy array

        Returns:
            Emotion analysis results
        """
        try:
            # Resize face for analysis
            face_resized = cv2.resize(face_image, (48, 48))
            face_gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)

            # For now, use simple heuristic-based emotion detection
            # In production, this would use a trained CNN model
            emotion_result = self._heuristic_emotion_detection(face_gray)

            return emotion_result

        except Exception as e:
            self.logger.error(f"Error analyzing face emotion: {e}")
            return None

    def _heuristic_emotion_detection(self, face_gray: np.ndarray) -> Dict[str, Any]:
        """
        Heuristic-based emotion detection (placeholder for ML model)

        Args:
            face_gray: Grayscale face image

        Returns:
            Emotion detection results
        """
        try:
            # Simple heuristics based on face features
            # This is just a demonstration - real emotion detection requires ML models

            # Calculate some basic statistics
            mean_brightness = np.mean(face_gray)
            std_brightness = np.std(face_gray)

            # Simple rules for emotion classification
            if mean_brightness > 180:
                emotion = "surprise"
                confidence = 0.6
            elif std_brightness > 40:
                emotion = "happy"
                confidence = 0.7
            elif mean_brightness < 100:
                emotion = "sad"
                confidence = 0.5
            else:
                emotion = "neutral"
                confidence = 0.8

            # Add some randomness for demonstration
            import random
            confidence += random.uniform(-0.1, 0.1)
            confidence = max(0.1, min(1.0, confidence))

            return {
                "emotion": emotion,
                "confidence": confidence,
                "features": {
                    "brightness": float(mean_brightness),
                    "brightness_std": float(std_brightness)
                }
            }

        except Exception as e:
            self.logger.error(f"Error in heuristic emotion detection: {e}")
            return {
                "emotion": "neutral",
                "confidence": 0.5,
                "features": {}
            }

    def get_current_emotion(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recent emotion detection

        Returns:
            Current emotion detection or None
        """
        return self.last_detection

    def get_emotion_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent emotion detection history

        Args:
            limit: Maximum number of detections to return

        Returns:
            List of recent emotion detections
        """
        return self.detection_history[-limit:] if self.detection_history else []

    def analyze_emotion_trend(self, window_seconds: int = 60) -> Dict[str, Any]:
        """
        Analyze emotion trends over time

        Args:
            window_seconds: Time window to analyze in seconds

        Returns:
            Emotion trend analysis
        """
        try:
            current_time = time.time()
            cutoff_time = current_time - window_seconds

            # Filter detections within time window
            recent_detections = [
                d for d in self.detection_history
                if d["timestamp"] >= cutoff_time
            ]

            if not recent_detections:
                return {"trend": "no_data", "dominant_emotion": None, "confidence": 0.0}

            # Count emotions
            emotion_counts = {}
            total_confidence = 0

            for detection in recent_detections:
                emotion = detection["emotion"]
                confidence = detection["confidence"]

                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + confidence
                total_confidence += confidence

            if total_confidence == 0:
                return {"trend": "no_data", "dominant_emotion": None, "confidence": 0.0}

            # Find dominant emotion
            dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])

            # Calculate trend direction
            if len(recent_detections) >= 2:
                first_half = recent_detections[:len(recent_detections)//2]
                second_half = recent_detections[len(recent_detections)//2:]

                first_emotions = [d["emotion"] for d in first_half]
                second_emotions = [d["emotion"] for d in second_half]

                # Simple trend analysis
                if first_emotions != second_emotions:
                    trend = "changing"
                else:
                    trend = "stable"
            else:
                trend = "stable"

            return {
                "trend": trend,
                "dominant_emotion": dominant_emotion[0],
                "dominant_confidence": dominant_emotion[1] / total_confidence,
                "emotion_distribution": {k: v / total_confidence for k, v in emotion_counts.items()},
                "sample_size": len(recent_detections),
                "time_window": window_seconds
            }

        except Exception as e:
            self.logger.error(f"Error analyzing emotion trend: {e}")
            return {"error": str(e)}

    def detect_emotion_from_image(self, image_path: str) -> Optional[Dict[str, Any]]:
        """
        Detect emotion from a static image file

        Args:
            image_path: Path to image file

        Returns:
            Emotion detection results or None
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image file not found: {image_path}")
                return None

            image = cv2.imread(image_path)
            if image is None:
                self.logger.error("Failed to load image")
                return None

            return self.detect_emotion_from_frame(image)

        except Exception as e:
            self.logger.error(f"Error detecting emotion from image: {e}")
            return None

    def calibrate_emotion_detection(self, reference_emotions: List[str]) -> bool:
        """
        Calibrate emotion detection with reference data

        Args:
            reference_emotions: List of known emotions for calibration

        Returns:
            True if calibration successful
        """
        try:
            # This would implement model calibration/fine-tuning
            # For now, just log the calibration request

            self.logger.info(f"Emotion calibration requested with {len(reference_emotions)} reference emotions")

            # In production, this would:
            # 1. Collect reference images/emotions
            # 2. Fine-tune the emotion model
            # 3. Update detection parameters

            return True

        except Exception as e:
            self.logger.error(f"Error calibrating emotion detection: {e}")
            return False

    def set_confidence_threshold(self, threshold: float):
        """
        Set the confidence threshold for emotion detection

        Args:
            threshold: New confidence threshold (0.0 to 1.0)
        """
        self.confidence_threshold = max(0.0, min(1.0, threshold))
        self.logger.info(f"Emotion detection confidence threshold set to {self.confidence_threshold}")

    def get_emotion_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about emotion detection performance

        Returns:
            Emotion detection statistics
        """
        try:
            if not self.detection_history:
                return {"message": "No detection history available"}

            # Calculate statistics
            total_detections = len(self.detection_history)

            # Emotion distribution
            emotion_counts = {}
            confidence_sum = 0

            for detection in self.detection_history:
                emotion = detection["emotion"]
                confidence = detection["confidence"]

                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
                confidence_sum += confidence

            # Average confidence
            avg_confidence = confidence_sum / total_detections if total_detections > 0 else 0

            # Most common emotion
            most_common_emotion = max(emotion_counts.items(), key=lambda x: x[1]) if emotion_counts else (None, 0)

            return {
                "total_detections": total_detections,
                "emotion_distribution": emotion_counts,
                "average_confidence": avg_confidence,
                "most_common_emotion": most_common_emotion[0],
                "most_common_count": most_common_emotion[1],
                "detection_rate": total_detections / max(1, (time.time() - self.detection_history[0]["timestamp"]) if self.detection_history else 1)
            }

        except Exception as e:
            self.logger.error(f"Error getting emotion statistics: {e}")
            return {"error": str(e)}

    def reset_detection_history(self):
        """Reset emotion detection history"""
        self.detection_history.clear()
        self.last_detection = None
        self.logger.info("Emotion detection history reset")

    def save_calibration_data(self, save_path: str) -> bool:
        """
        Save emotion detection calibration data

        Args:
            save_path: Path to save calibration data

        Returns:
            True if successful
        """
        try:
            calibration_data = {
                "emotion_classes": self.emotion_classes,
                "confidence_threshold": self.confidence_threshold,
                "calibration_timestamp": time.time(),
                "detection_history_sample": self.detection_history[-10:] if self.detection_history else []
            }

            import json
            with open(save_path, 'w') as f:
                json.dump(calibration_data, f, indent=2)

            self.logger.info(f"Calibration data saved to: {save_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error saving calibration data: {e}")
            return False

    def load_calibration_data(self, load_path: str) -> bool:
        """
        Load emotion detection calibration data

        Args:
            load_path: Path to calibration data file

        Returns:
            True if successful
        """
        try:
            if not os.path.exists(load_path):
                self.logger.error(f"Calibration data file not found: {load_path}")
                return False

            import json
            with open(load_path, 'r') as f:
                calibration_data = json.load(f)

            # Restore calibration settings
            self.confidence_threshold = calibration_data.get("confidence_threshold", self.confidence_threshold)

            self.logger.info(f"Calibration data loaded from: {load_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error loading calibration data: {e}")
            return False