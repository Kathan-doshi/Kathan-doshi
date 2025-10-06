"""
Emotion Recognition Engine for Yui AI Companion
Handles multi-modal emotion detection using speech, facial expressions, and text sentiment.
"""

import logging
import numpy as np
import cv2
import librosa
import pickle
import os
from typing import Dict, List, Optional, Tuple, Any
import threading
import time
from datetime import datetime, timedelta
import tempfile
import wave

# For text sentiment analysis
try:
    from textblob import TextBlob
except ImportError:
    TextBlob = None

# For facial emotion recognition
try:
    from fer import FER
except ImportError:
    FER = None

class EmotionEngine:
    """Manages multi-modal emotion recognition and fusion"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # Emotion categories
        self.emotions = ['happy', 'sad', 'angry', 'fear', 'surprise', 'disgust', 'neutral']
        
        # Emotion history for temporal smoothing
        self.emotion_history: List[Dict[str, Any]] = []
        self.max_history_length = 10
        
        # Confidence thresholds
        self.confidence_threshold = 0.6
        self.fusion_weights = {
            'speech': 0.4,
            'facial': 0.4, 
            'text': 0.2
        }
        
        # Initialize emotion recognition models
        self.speech_emotion_model = None
        self.facial_emotion_detector = None
        
        # Webcam for facial emotion detection
        self.webcam = None
        self.webcam_active = False
        self.facial_detection_thread = None
        self.latest_facial_emotion = None
        
        self._initialize_models()
        self._start_facial_detection()
    
    def _initialize_models(self) -> None:
        """Initialize emotion recognition models"""
        try:
            # Initialize facial emotion recognition
            if FER is not None:
                self.facial_emotion_detector = FER(mtcnn=True)
                self.logger.info("Facial emotion detector initialized")
            else:
                self.logger.warning("FER library not available. Install with: pip install fer")
            
            # Load or initialize speech emotion model
            model_path = self.config.get('models.emotion.model_path', 'assets/emotion_model.pkl')
            if os.path.exists(model_path):
                try:
                    with open(model_path, 'rb') as f:
                        self.speech_emotion_model = pickle.load(f)
                    self.logger.info("Speech emotion model loaded")
                except Exception as e:
                    self.logger.warning(f"Failed to load speech emotion model: {e}")
            else:
                self.logger.info("Speech emotion model not found. Using basic audio features.")
            
            # Check text sentiment analysis
            if TextBlob is None:
                self.logger.warning("TextBlob not available. Install with: pip install textblob")
            
        except Exception as e:
            self.logger.error(f"Error initializing emotion models: {e}")
    
    def _start_facial_detection(self) -> None:
        """Start facial emotion detection thread"""
        try:
            webcam_device = self.config.get('system.webcam_device', 0)
            self.webcam = cv2.VideoCapture(webcam_device)
            
            if self.webcam.isOpened():
                self.webcam_active = True
                self.facial_detection_thread = threading.Thread(
                    target=self._facial_detection_loop, daemon=True
                )
                self.facial_detection_thread.start()
                self.logger.info("Facial emotion detection started")
            else:
                self.logger.warning("Could not open webcam for facial emotion detection")
                
        except Exception as e:
            self.logger.error(f"Error starting facial detection: {e}")
    
    def _facial_detection_loop(self) -> None:
        """Continuous facial emotion detection loop"""
        while self.webcam_active and self.webcam.isOpened():
            try:
                ret, frame = self.webcam.read()
                if not ret:
                    time.sleep(0.1)
                    continue
                
                # Detect emotions in the frame
                if self.facial_emotion_detector:
                    emotions = self.facial_emotion_detector.detect_emotions(frame)
                    
                    if emotions:
                        # Get the dominant emotion from the first face detected
                        dominant_emotion = self.facial_emotion_detector.top_emotion(frame)
                        if dominant_emotion:
                            emotion_name, confidence = dominant_emotion
                            
                            self.latest_facial_emotion = {
                                'emotion': emotion_name,
                                'confidence': confidence,
                                'timestamp': time.time(),
                                'source': 'facial'
                            }
                
                # Limit frame rate to reduce CPU usage
                time.sleep(0.5)  # 2 FPS
                
            except Exception as e:
                self.logger.error(f"Error in facial detection loop: {e}")
                time.sleep(1)
    
    def analyze_speech_emotion(self, audio_data: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """
        Analyze emotion from speech audio data
        
        Args:
            audio_data: Audio samples as numpy array
            sample_rate: Sample rate of audio
            
        Returns:
            Dictionary with emotion analysis results
        """
        try:
            # Extract audio features
            features = self._extract_audio_features(audio_data, sample_rate)
            
            if self.speech_emotion_model:
                # Use trained model for prediction
                emotion_probs = self.speech_emotion_model.predict_proba([features])[0]
                emotion_labels = self.speech_emotion_model.classes_
                
                # Get top emotion
                max_idx = np.argmax(emotion_probs)
                emotion = emotion_labels[max_idx]
                confidence = emotion_probs[max_idx]
            else:
                # Use basic heuristics based on audio features
                emotion, confidence = self._basic_speech_emotion_analysis(features)
            
            return {
                'emotion': emotion,
                'confidence': confidence,
                'timestamp': time.time(),
                'source': 'speech',
                'features': features
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing speech emotion: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'timestamp': time.time(),
                'source': 'speech'
            }
    
    def _extract_audio_features(self, audio_data: np.ndarray, sample_rate: int) -> Dict[str, float]:
        """Extract features from audio for emotion recognition"""
        try:
            # Normalize audio
            audio_data = audio_data.astype(np.float32) / np.max(np.abs(audio_data))
            
            # Extract features using librosa
            features = {}
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=sample_rate)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            features['spectral_centroid_std'] = np.std(spectral_centroids)
            
            # Spectral rolloff
            rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=sample_rate)[0]
            features['rolloff_mean'] = np.mean(rolloff)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            features['zcr_mean'] = np.mean(zcr)
            features['zcr_std'] = np.std(zcr)
            
            # MFCC features
            mfccs = librosa.feature.mfcc(y=audio_data, sr=sample_rate, n_mfcc=13)
            for i in range(13):
                features[f'mfcc_{i}_mean'] = np.mean(mfccs[i])
                features[f'mfcc_{i}_std'] = np.std(mfccs[i])
            
            # Chroma features
            chroma = librosa.feature.chroma_stft(y=audio_data, sr=sample_rate)
            features['chroma_mean'] = np.mean(chroma)
            
            # Tempo
            tempo, _ = librosa.beat.beat_track(y=audio_data, sr=sample_rate)
            features['tempo'] = tempo
            
            # RMS energy
            rms = librosa.feature.rms(y=audio_data)[0]
            features['rms_mean'] = np.mean(rms)
            features['rms_std'] = np.std(rms)
            
            return features
            
        except Exception as e:
            self.logger.error(f"Error extracting audio features: {e}")
            return {}
    
    def _basic_speech_emotion_analysis(self, features: Dict[str, float]) -> Tuple[str, float]:
        """Basic emotion analysis using audio feature heuristics"""
        try:
            # Simple heuristic rules based on audio features
            spectral_centroid = features.get('spectral_centroid_mean', 0)
            zcr_mean = features.get('zcr_mean', 0)
            rms_mean = features.get('rms_mean', 0)
            tempo = features.get('tempo', 120)
            
            # Normalize features for comparison
            energy_level = min(rms_mean * 1000, 1.0)  # Normalize RMS
            pitch_level = min(spectral_centroid / 2000, 1.0)  # Normalize spectral centroid
            
            # Emotion classification rules
            if energy_level > 0.7 and pitch_level > 0.6 and tempo > 140:
                return 'happy', 0.7
            elif energy_level > 0.8 and zcr_mean > 0.1:
                return 'angry', 0.6
            elif energy_level < 0.3 and pitch_level < 0.4:
                return 'sad', 0.6
            elif zcr_mean > 0.15:
                return 'fear', 0.5
            else:
                return 'neutral', 0.8
                
        except Exception as e:
            self.logger.error(f"Error in basic speech emotion analysis: {e}")
            return 'neutral', 0.0
    
    def analyze_text_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze emotion/sentiment from text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with sentiment analysis results
        """
        try:
            if not TextBlob:
                return {
                    'emotion': 'neutral',
                    'confidence': 0.0,
                    'timestamp': time.time(),
                    'source': 'text'
                }
            
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity  # -1 to 1
            subjectivity = blob.sentiment.subjectivity  # 0 to 1
            
            # Convert polarity to emotion categories
            if polarity > 0.3:
                emotion = 'happy'
                confidence = min(polarity, 1.0)
            elif polarity < -0.3:
                emotion = 'sad'
                confidence = min(abs(polarity), 1.0)
            elif subjectivity > 0.7:
                # High subjectivity might indicate strong emotions
                if polarity > 0:
                    emotion = 'surprise'
                else:
                    emotion = 'angry'
                confidence = subjectivity * 0.6
            else:
                emotion = 'neutral'
                confidence = 1.0 - abs(polarity)
            
            # Check for specific emotional keywords
            emotion_keywords = {
                'happy': ['happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'love'],
                'sad': ['sad', 'depressed', 'down', 'upset', 'disappointed', 'hurt'],
                'angry': ['angry', 'mad', 'furious', 'annoyed', 'irritated', 'frustrated'],
                'fear': ['scared', 'afraid', 'worried', 'anxious', 'nervous', 'terrified'],
                'surprise': ['surprised', 'shocked', 'amazed', 'wow', 'incredible']
            }
            
            text_lower = text.lower()
            for emotion_type, keywords in emotion_keywords.items():
                keyword_count = sum(1 for keyword in keywords if keyword in text_lower)
                if keyword_count > 0:
                    # Boost confidence if keywords are found
                    if emotion_type == emotion:
                        confidence = min(confidence + (keyword_count * 0.2), 1.0)
                    else:
                        # Override if strong keyword presence
                        if keyword_count >= 2:
                            emotion = emotion_type
                            confidence = 0.8
            
            return {
                'emotion': emotion,
                'confidence': confidence,
                'polarity': polarity,
                'subjectivity': subjectivity,
                'timestamp': time.time(),
                'source': 'text'
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing text sentiment: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'timestamp': time.time(),
                'source': 'text'
            }
    
    def get_current_facial_emotion(self) -> Optional[Dict[str, Any]]:
        """Get the latest facial emotion detection result"""
        if self.latest_facial_emotion:
            # Check if the detection is recent (within last 5 seconds)
            if time.time() - self.latest_facial_emotion['timestamp'] < 5.0:
                return self.latest_facial_emotion
        return None
    
    def fuse_emotions(self, speech_emotion: Optional[Dict[str, Any]] = None,
                     facial_emotion: Optional[Dict[str, Any]] = None,
                     text_emotion: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Fuse emotions from multiple modalities
        
        Args:
            speech_emotion: Speech emotion analysis result
            facial_emotion: Facial emotion analysis result  
            text_emotion: Text sentiment analysis result
            
        Returns:
            Fused emotion result
        """
        try:
            emotions_data = []
            
            # Collect available emotion data
            if speech_emotion and speech_emotion['confidence'] > 0.3:
                emotions_data.append(speech_emotion)
            
            if facial_emotion and facial_emotion['confidence'] > 0.3:
                emotions_data.append(facial_emotion)
            
            if text_emotion and text_emotion['confidence'] > 0.3:
                emotions_data.append(text_emotion)
            
            if not emotions_data:
                return {
                    'primary_emotion': 'neutral',
                    'confidence': 0.5,
                    'emotions': {},
                    'timestamp': time.time(),
                    'sources': []
                }
            
            # Weighted fusion
            emotion_scores = {}
            total_weight = 0
            
            for emotion_data in emotions_data:
                source = emotion_data['source']
                emotion = emotion_data['emotion']
                confidence = emotion_data['confidence']
                weight = self.fusion_weights.get(source, 0.33)
                
                if emotion not in emotion_scores:
                    emotion_scores[emotion] = 0
                
                emotion_scores[emotion] += confidence * weight
                total_weight += weight
            
            # Normalize scores
            if total_weight > 0:
                for emotion in emotion_scores:
                    emotion_scores[emotion] /= total_weight
            
            # Get primary emotion
            primary_emotion = max(emotion_scores, key=emotion_scores.get)
            primary_confidence = emotion_scores[primary_emotion]
            
            # Apply temporal smoothing
            fused_result = {
                'primary_emotion': primary_emotion,
                'confidence': primary_confidence,
                'emotions': emotion_scores,
                'timestamp': time.time(),
                'sources': [data['source'] for data in emotions_data]
            }
            
            # Add to history
            self.emotion_history.append(fused_result)
            if len(self.emotion_history) > self.max_history_length:
                self.emotion_history.pop(0)
            
            # Apply temporal smoothing
            smoothed_result = self._apply_temporal_smoothing(fused_result)
            
            return smoothed_result
            
        except Exception as e:
            self.logger.error(f"Error fusing emotions: {e}")
            return {
                'primary_emotion': 'neutral',
                'confidence': 0.0,
                'emotions': {},
                'timestamp': time.time(),
                'sources': []
            }
    
    def _apply_temporal_smoothing(self, current_result: Dict[str, Any]) -> Dict[str, Any]:
        """Apply temporal smoothing to emotion results"""
        try:
            if len(self.emotion_history) < 3:
                return current_result
            
            # Get recent emotions (last 3 detections)
            recent_emotions = self.emotion_history[-3:]
            
            # Calculate weighted average with more weight on recent detections
            weights = [0.2, 0.3, 0.5]  # Increasing weight for more recent
            
            smoothed_scores = {}
            for i, emotion_data in enumerate(recent_emotions):
                weight = weights[i]
                for emotion, score in emotion_data['emotions'].items():
                    if emotion not in smoothed_scores:
                        smoothed_scores[emotion] = 0
                    smoothed_scores[emotion] += score * weight
            
            # Get smoothed primary emotion
            if smoothed_scores:
                primary_emotion = max(smoothed_scores, key=smoothed_scores.get)
                primary_confidence = smoothed_scores[primary_emotion]
                
                return {
                    'primary_emotion': primary_emotion,
                    'confidence': primary_confidence,
                    'emotions': smoothed_scores,
                    'timestamp': current_result['timestamp'],
                    'sources': current_result['sources'],
                    'smoothed': True
                }
            
            return current_result
            
        except Exception as e:
            self.logger.error(f"Error applying temporal smoothing: {e}")
            return current_result
    
    def analyze_audio_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze emotion from an audio file"""
        try:
            # Load audio file
            audio_data, sample_rate = librosa.load(file_path, sr=16000)
            
            # Analyze emotion
            return self.analyze_speech_emotion(audio_data, sample_rate)
            
        except Exception as e:
            self.logger.error(f"Error analyzing audio file {file_path}: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'timestamp': time.time(),
                'source': 'speech'
            }
    
    def get_emotion_history(self, minutes: int = 10) -> List[Dict[str, Any]]:
        """Get emotion history for the last N minutes"""
        cutoff_time = time.time() - (minutes * 60)
        return [
            emotion for emotion in self.emotion_history
            if emotion['timestamp'] > cutoff_time
        ]
    
    def get_dominant_emotion_trend(self, minutes: int = 10) -> Dict[str, Any]:
        """Get the dominant emotion trend over the last N minutes"""
        history = self.get_emotion_history(minutes)
        
        if not history:
            return {'emotion': 'neutral', 'confidence': 0.0, 'trend': 'stable'}
        
        # Count emotion occurrences
        emotion_counts = {}
        recent_emotions = []
        
        for emotion_data in history:
            emotion = emotion_data['primary_emotion']
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            recent_emotions.append(emotion)
        
        # Get dominant emotion
        dominant_emotion = max(emotion_counts, key=emotion_counts.get)
        confidence = emotion_counts[dominant_emotion] / len(history)
        
        # Determine trend
        if len(recent_emotions) >= 3:
            recent_3 = recent_emotions[-3:]
            if all(e == recent_3[0] for e in recent_3):
                trend = 'stable'
            elif recent_3[-1] in ['happy', 'surprise'] and recent_3[0] in ['sad', 'angry']:
                trend = 'improving'
            elif recent_3[-1] in ['sad', 'angry'] and recent_3[0] in ['happy', 'neutral']:
                trend = 'declining'
            else:
                trend = 'variable'
        else:
            trend = 'stable'
        
        return {
            'emotion': dominant_emotion,
            'confidence': confidence,
            'trend': trend,
            'emotion_counts': emotion_counts
        }
    
    def cleanup(self) -> None:
        """Clean up resources"""
        self.webcam_active = False
        if self.webcam:
            self.webcam.release()
        if self.facial_detection_thread:
            self.facial_detection_thread.join(timeout=2)
        self.logger.info("Emotion Engine cleaned up")