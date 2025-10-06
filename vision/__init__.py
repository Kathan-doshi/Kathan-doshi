"""
Vision modules for Yui
Webcam management, facial recognition, OCR, screen recording
"""
from .webcam_manager import WebcamManager
from .screen_analyzer import ScreenAnalyzer
from .visual_recognition import VisualRecognition

__all__ = ['WebcamManager', 'ScreenAnalyzer', 'VisualRecognition']
