"""
Emotion Recognition Engine
Fuses data from vocal tone, facial expressions, and text sentiment
to determine the user's emotional state
"""
import numpy as np
from typing import Dict, Optional, Tuple
import librosa
from pathlib import Path


class EmotionEngine:
    """
    Hybrid Emotional Core that fuses multiple emotion detection sources:
    1. Vocal Tone (Speech Emotion Recognition)
    2. Facial Expressions (from webcam via vision module)
    3. Text Sentiment (from transcribed speech)
    """
    
    # Emotion categories
    EMOTIONS = ['neutral', 'happy', 'sad', 'angry', 'fearful', 'surprised', 'frustrated']
    
    def __init__(self, config_manager):
        self.config = config_manager
        
        # Weights for emotion fusion (can be adjusted)
        self.weights = {
            'vocal': 0.4,
            'facial': 0.4,
            'text': 0.2
        }
        
        # Emotion history for smoothing
        self.emotion_history = []
        self.history_size = 5
    
    def analyze_emotion(
        self,
        audio_path: Optional[str] = None,
        facial_data: Optional[Dict] = None,
        text: Optional[str] = None
    ) -> Tuple[str, float, Dict[str, float]]:
        """
        Analyze emotion from multiple sources and fuse results
        
        Args:
            audio_path: Path to audio file for vocal analysis
            facial_data: Dictionary with facial expression data
            text: Transcribed text for sentiment analysis
        
        Returns:
            Tuple of (primary_emotion, confidence, all_emotion_scores)
        """
        emotion_scores = {emotion: 0.0 for emotion in self.EMOTIONS}
        
        # Analyze vocal tone
        if audio_path:
            vocal_emotions = self._analyze_vocal_tone(audio_path)
            for emotion, score in vocal_emotions.items():
                emotion_scores[emotion] += score * self.weights['vocal']
        
        # Analyze facial expression
        if facial_data:
            facial_emotions = self._analyze_facial_expression(facial_data)
            for emotion, score in facial_emotions.items():
                emotion_scores[emotion] += score * self.weights['facial']
        
        # Analyze text sentiment
        if text:
            text_emotions = self._analyze_text_sentiment(text)
            for emotion, score in text_emotions.items():
                emotion_scores[emotion] += score * self.weights['text']
        
        # Normalize scores
        total = sum(emotion_scores.values())
        if total > 0:
            emotion_scores = {k: v/total for k, v in emotion_scores.items()}
        
        # Get primary emotion
        primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])
        
        # Add to history for smoothing
        self.emotion_history.append(primary_emotion[0])
        if len(self.emotion_history) > self.history_size:
            self.emotion_history.pop(0)
        
        # Use most common emotion from recent history
        smoothed_emotion = max(set(self.emotion_history), key=self.emotion_history.count)
        smoothed_confidence = emotion_scores[smoothed_emotion]
        
        return smoothed_emotion, smoothed_confidence, emotion_scores
    
    def _analyze_vocal_tone(self, audio_path: str) -> Dict[str, float]:
        """
        Analyze vocal tone from audio file
        Uses acoustic features to detect emotional state
        
        This is a simplified version. In production, you would use:
        - A pre-trained SER model (like wav2vec2-emotion)
        - Or train your own model on datasets like RAVDESS, CREMA-D
        """
        try:
            # Load audio
            y, sr = librosa.load(audio_path, sr=16000)
            
            # Extract acoustic features
            features = self._extract_acoustic_features(y, sr)
            
            # Simple rule-based emotion detection (replace with ML model)
            emotion_scores = self._simple_vocal_emotion_classifier(features)
            
            return emotion_scores
            
        except Exception as e:
            print(f"Vocal emotion analysis error: {e}")
            return {emotion: 1.0/len(self.EMOTIONS) for emotion in self.EMOTIONS}
    
    def _extract_acoustic_features(self, audio: np.ndarray, sr: int) -> Dict[str, float]:
        """Extract acoustic features from audio"""
        features = {}
        
        # Pitch (fundamental frequency)
        pitches, magnitudes = librosa.piptrack(y=audio, sr=sr)
        pitch_mean = np.mean(pitches[pitches > 0]) if np.any(pitches > 0) else 0
        features['pitch_mean'] = pitch_mean
        
        # Energy
        energy = np.sum(librosa.feature.rms(y=audio))
        features['energy'] = energy
        
        # Speaking rate (zero crossing rate as proxy)
        zcr = np.mean(librosa.feature.zero_crossing_rate(audio))
        features['speaking_rate'] = zcr
        
        # Spectral features
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr))
        features['spectral_centroid'] = spectral_centroid
        
        # MFCC (Mel-frequency cepstral coefficients)
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
        features['mfcc_mean'] = np.mean(mfccs)
        features['mfcc_std'] = np.std(mfccs)
        
        return features
    
    def _simple_vocal_emotion_classifier(self, features: Dict[str, float]) -> Dict[str, float]:
        """
        Simple rule-based vocal emotion classifier
        Replace this with a trained ML model for better accuracy
        """
        scores = {emotion: 0.0 for emotion in self.EMOTIONS}
        
        # High energy + high pitch = excited/happy
        if features['energy'] > 100 and features['pitch_mean'] > 200:
            scores['happy'] = 0.7
            scores['excited'] = 0.3
        
        # Low energy + low pitch = sad
        elif features['energy'] < 50 and features['pitch_mean'] < 150:
            scores['sad'] = 0.6
            scores['neutral'] = 0.4
        
        # High energy + variable pitch = angry/frustrated
        elif features['energy'] > 100 and features.get('mfcc_std', 0) > 50:
            scores['angry'] = 0.5
            scores['frustrated'] = 0.5
        
        # Default to neutral
        else:
            scores['neutral'] = 1.0
        
        return scores
    
    def _analyze_facial_expression(self, facial_data: Dict) -> Dict[str, float]:
        """
        Analyze facial expression data
        
        Args:
            facial_data: Dictionary containing facial landmarks or expression scores
        
        Returns:
            Emotion scores
        """
        # If facial_data already contains emotion scores, use them
        if 'emotions' in facial_data:
            return facial_data['emotions']
        
        # Otherwise, return neutral
        return {'neutral': 1.0}
    
    def _analyze_text_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment from text
        Uses keyword matching and simple heuristics
        
        For production, consider using:
        - VADER sentiment analyzer
        - Transformers-based models (like RoBERTa for sentiment)
        """
        text_lower = text.lower()
        scores = {emotion: 0.0 for emotion in self.EMOTIONS}
        
        # Happy keywords
        happy_words = ['happy', 'great', 'awesome', 'wonderful', 'excited', 'love', 'amazing', 'fantastic']
        happy_count = sum(1 for word in happy_words if word in text_lower)
        
        # Sad keywords
        sad_words = ['sad', 'depressed', 'unhappy', 'miserable', 'disappointed', 'upset']
        sad_count = sum(1 for word in sad_words if word in text_lower)
        
        # Angry keywords
        angry_words = ['angry', 'furious', 'mad', 'hate', 'annoying', 'irritated']
        angry_count = sum(1 for word in angry_words if word in text_lower)
        
        # Frustrated keywords
        frustrated_words = ['frustrated', 'stuck', 'confused', 'difficult', 'struggle', 'problem']
        frustrated_count = sum(1 for word in frustrated_words if word in text_lower)
        
        # Calculate scores
        total = happy_count + sad_count + angry_count + frustrated_count
        
        if total > 0:
            scores['happy'] = happy_count / total
            scores['sad'] = sad_count / total
            scores['angry'] = angry_count / total
            scores['frustrated'] = frustrated_count / total
        else:
            scores['neutral'] = 1.0
        
        return scores
    
    def get_emotional_response_strategy(self, emotion: str) -> Dict[str, any]:
        """
        Get the appropriate response strategy based on detected emotion
        This implements the "Adaptive Empathy" model
        
        Args:
            emotion: The detected emotion
        
        Returns:
            Strategy dictionary with response guidelines
        """
        strategies = {
            'sad': {
                'mode': 'listener',
                'priority': 'emotional_support',
                'tone': 'gentle',
                'suggestions': [
                    "I'm here for you, master.",
                    "Would you like to talk about it?",
                    "Take your time. I'm listening."
                ]
            },
            'frustrated': {
                'mode': 'listener_then_solver',
                'priority': 'understand_problem',
                'tone': 'supportive',
                'suggestions': [
                    "That sounds frustrating. What's troubling you?",
                    "Let's see if we can figure this out together.",
                    "I'm here to help, Kathan."
                ]
            },
            'angry': {
                'mode': 'listener',
                'priority': 'de_escalation',
                'tone': 'calm',
                'suggestions': [
                    "I understand you're upset.",
                    "I'm here when you're ready to talk.",
                    "Take a moment if you need to."
                ]
            },
            'happy': {
                'mode': 'enthusiastic',
                'priority': 'share_joy',
                'tone': 'energetic',
                'suggestions': [
                    "That's wonderful, master!",
                    "I'm so happy for you!",
                    "Tell me more about it!"
                ]
            },
            'neutral': {
                'mode': 'balanced',
                'priority': 'be_helpful',
                'tone': 'friendly',
                'suggestions': [
                    "How can I help you today?",
                    "What would you like to do?",
                    "I'm ready when you are!"
                ]
            }
        }
        
        return strategies.get(emotion, strategies['neutral'])
    
    def is_negative_emotion(self, emotion: str) -> bool:
        """Check if the detected emotion is negative"""
        negative_emotions = ['sad', 'angry', 'fearful', 'frustrated']
        return emotion in negative_emotions
    
    def is_positive_emotion(self, emotion: str) -> bool:
        """Check if the detected emotion is positive"""
        positive_emotions = ['happy', 'excited', 'surprised']
        return emotion in positive_emotions
