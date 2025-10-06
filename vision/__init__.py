"""
Vision modules for Yui AI companion

This package contains computer vision modules for visual analysis:
- Webcam Manager: Camera input handling
- Visual Analyzer: Image and video analysis
- Emotion Detector: Facial emotion recognition
"""

from .webcam_manager import WebcamManager
from .visual_analyzer import VisualAnalyzer
from .emotion_detector import EmotionDetector

__all__ = [
    'WebcamManager',
    'VisualAnalyzer',
    'EmotionDetector'
]