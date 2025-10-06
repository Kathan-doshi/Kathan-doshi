"""
Hybrid Emotional Core for Yui AI Companion

Integrates multiple emotion detection sources (vocal, facial, text) into
a unified emotional state for adaptive empathy and personality.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import statistics

class EmotionalCore:
    """
    Hybrid Emotional Core for comprehensive emotion analysis

    Combines vocal tone, facial expressions, and text sentiment analysis
    to determine the user's emotional state and adapt Yui's responses accordingly.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Emotional_Core")

        # Emotional state tracking
        self.current_emotion = {
            "overall": "neutral",
            "confidence": 0.5,
            "sources": {
                "vocal": {"emotion": "neutral", "confidence": 0.0},
                "facial": {"emotion": "neutral", "confidence": 0.0},
                "text": {"emotion": "neutral", "confidence": 0.0}
            },
            "timestamp": time.time()
        }

        # Emotion history for trend analysis
        self.emotion_history = deque(maxlen=50)  # Last 50 emotion states

        # Source weights (how much to trust each source)
        self.source_weights = {
            "vocal": 0.4,
            "facial": 0.3,
            "text": 0.3
        }

        # Emotion mapping for consistency
        self.emotion_categories = {
            "positive": ["happy", "excited", "joyful", "pleased", "satisfied"],
            "negative": ["sad", "angry", "frustrated", "disappointed", "anxious"],
            "neutral": ["neutral", "calm", "indifferent"],
            "surprise": ["surprised", "shocked", "amazed"]
        }

        # Reverse mapping for categorization
        self.emotion_to_category = {}
        for category, emotions in self.emotion_categories.items():
            for emotion in emotions:
                self.emotion_to_category[emotion] = category

        # Adaptive response patterns
        self.response_patterns = {
            "positive": {
                "tone": "enthusiastic",
                "expressions": ["wonderful", "fantastic", "amazing", "great"],
                "actions": ["celebrate", "compliment", "encourage"]
            },
            "negative": {
                "tone": "empathetic",
                "expressions": ["I'm sorry", "that sounds difficult", "I understand"],
                "actions": ["listen", "comfort", "offer_help"]
            },
            "neutral": {
                "tone": "friendly",
                "expressions": ["I see", "interesting", "tell me more"],
                "actions": ["ask_questions", "provide_info", "engage"]
            },
            "surprise": {
                "tone": "curious",
                "expressions": ["really?", "that's surprising", "wow"],
                "actions": ["ask_for_details", "express_interest"]
            }
        }

    def analyze_emotion(self,
                       text_emotion: str = None,
                       vocal_emotion: str = None,
                       facial_emotion: str = None,
                       context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze emotion from multiple sources

        Args:
            text_emotion: Emotion detected from text
            vocal_emotion: Emotion detected from voice
            facial_emotion: Emotion detected from facial expressions
            context: Additional context for emotion analysis

        Returns:
            Unified emotional state
        """
        try:
            current_time = time.time()

            # Update source emotions
            if text_emotion:
                self.current_emotion["sources"]["text"] = {
                    "emotion": text_emotion,
                    "confidence": 0.8,  # High confidence for text analysis
                    "timestamp": current_time
                }

            if vocal_emotion:
                self.current_emotion["sources"]["vocal"] = {
                    "emotion": vocal_emotion,
                    "confidence": 0.7,  # Medium-high confidence for vocal
                    "timestamp": current_time
                }

            if facial_emotion:
                self.current_emotion["sources"]["facial"] = {
                    "emotion": facial_emotion,
                    "confidence": 0.6,  # Medium confidence for facial
                    "timestamp": current_time
                }

            # Calculate unified emotion
            unified_emotion = self._calculate_unified_emotion()

            # Update current emotion state
            self.current_emotion.update({
                "overall": unified_emotion["emotion"],
                "confidence": unified_emotion["confidence"],
                "timestamp": current_time,
                "category": self._get_emotion_category(unified_emotion["emotion"])
            })

            # Add to history
            self.emotion_history.append(self.current_emotion.copy())

            return self.current_emotion.copy()

        except Exception as e:
            self.logger.error(f"Error analyzing emotion: {e}")
            return self.current_emotion.copy()

    def _calculate_unified_emotion(self) -> Dict[str, Any]:
        """
        Calculate unified emotion from multiple sources

        Returns:
            Unified emotion result with confidence
        """
        try:
            # Weight emotions by source reliability and recency
            weighted_emotions = defaultdict(float)
            total_weight = 0

            for source, data in self.current_emotion["sources"].items():
                if data["confidence"] > 0:
                    # Weight by source reliability and confidence
                    source_weight = self.source_weights.get(source, 0.3)
                    final_weight = source_weight * data["confidence"]

                    # Boost weight for recent detections
                    time_decay = self._calculate_time_decay(data["timestamp"])
                    final_weight *= time_decay

                    emotion = data["emotion"]
                    weighted_emotions[emotion] += final_weight
                    total_weight += final_weight

            if total_weight == 0:
                return {
                    "emotion": "neutral",
                    "confidence": 0.3,
                    "sources": 0
                }

            # Find emotion with highest weighted score
            best_emotion = max(weighted_emotions.items(), key=lambda x: x[1])

            return {
                "emotion": best_emotion[0],
                "confidence": min(best_emotion[1] / total_weight, 1.0),
                "sources": len([s for s in self.current_emotion["sources"].values() if s["confidence"] > 0])
            }

        except Exception as e:
            self.logger.error(f"Error calculating unified emotion: {e}")
            return {
                "emotion": "neutral",
                "confidence": 0.3,
                "sources": 0
            }

    def _calculate_time_decay(self, timestamp: float, half_life: float = 30.0) -> float:
        """
        Calculate time decay factor for emotion sources

        Args:
            timestamp: Source timestamp
            half_life: Half-life in seconds

        Returns:
            Decay factor (0.0 to 1.0)
        """
        age = time.time() - timestamp
        return 0.5 ** (age / half_life)

    def _get_emotion_category(self, emotion: str) -> str:
        """Get the category of an emotion"""
        return self.emotion_to_category.get(emotion, "neutral")

    def get_response_strategy(self, emotion_state: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Get response strategy based on emotional state

        Args:
            emotion_state: Current emotional state (uses current if None)

        Returns:
            Response strategy configuration
        """
        if emotion_state is None:
            emotion_state = self.current_emotion

        emotion = emotion_state.get("overall", "neutral")
        category = self._get_emotion_category(emotion)

        strategy = self.response_patterns.get(category, self.response_patterns["neutral"]).copy()

        # Adjust strategy based on confidence
        confidence = emotion_state.get("confidence", 0.5)
        if confidence < 0.4:
            strategy["tone"] = "cautious"
            strategy["expressions"] = ["I'm not entirely sure, but"] + strategy["expressions"]

        # Add context-specific adjustments
        strategy.update({
            "emotion_detected": emotion,
            "confidence": confidence,
            "category": category,
            "should_listen_first": category == "negative" and confidence > 0.6,
            "should_celebrate": category == "positive" and confidence > 0.7
        })

        return strategy

    def detect_emotion_change(self, threshold: float = 0.3) -> Optional[Dict[str, Any]]:
        """
        Detect significant emotion changes

        Args:
            threshold: Minimum confidence change to trigger detection

        Returns:
            Change detection info or None if no significant change
        """
        try:
            if len(self.emotion_history) < 3:
                return None

            # Compare recent emotions with earlier ones
            recent = list(self.emotion_history)[-5:]  # Last 5 states
            earlier = list(self.emotion_history)[:-5]  # All but last 5

            if not recent or not earlier:
                return None

            # Calculate average emotions
            recent_avg = self._calculate_average_emotion(recent)
            earlier_avg = self._calculate_average_emotion(earlier)

            # Calculate change magnitude
            change_magnitude = abs(recent_avg["confidence"] - earlier_avg["confidence"])

            if change_magnitude >= threshold:
                return {
                    "from_emotion": earlier_avg["emotion"],
                    "to_emotion": recent_avg["emotion"],
                    "change_magnitude": change_magnitude,
                    "timestamp": time.time(),
                    "trend": "improving" if recent_avg["confidence"] > earlier_avg["confidence"] else "declining"
                }

            return None

        except Exception as e:
            self.logger.error(f"Error detecting emotion change: {e}")
            return None

    def _calculate_average_emotion(self, emotion_states: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate average emotion from a list of states"""
        if not emotion_states:
            return {"emotion": "neutral", "confidence": 0.0}

        # Count emotions
        emotion_counts = defaultdict(float)
        total_weight = 0

        for state in emotion_states:
            emotion = state.get("overall", "neutral")
            confidence = state.get("confidence", 0.5)
            emotion_counts[emotion] += confidence
            total_weight += confidence

        if total_weight == 0:
            return {"emotion": "neutral", "confidence": 0.0}

        best_emotion = max(emotion_counts.items(), key=lambda x: x[1])

        return {
            "emotion": best_emotion[0],
            "confidence": best_emotion[1] / total_weight
        }

    def get_emotion_context(self) -> Dict[str, Any]:
        """
        Get comprehensive emotion context for response generation

        Returns:
            Emotion context for LLM prompting
        """
        try:
            return {
                "current_emotion": self.current_emotion,
                "emotion_history": list(self.emotion_history)[-10:],  # Last 10 states
                "response_strategy": self.get_response_strategy(),
                "emotion_trends": self._analyze_emotion_trends(),
                "confidence_level": self.current_emotion.get("confidence", 0.5)
            }

        except Exception as e:
            self.logger.error(f"Error getting emotion context: {e}")
            return {"current_emotion": self.current_emotion}

    def _analyze_emotion_trends(self) -> Dict[str, Any]:
        """Analyze emotion trends over time"""
        try:
            if len(self.emotion_history) < 5:
                return {"trend": "insufficient_data"}

            # Analyze last 10 vs previous 10 states
            total_states = len(self.emotion_history)
            midpoint = total_states // 2

            recent_states = list(self.emotion_history)[midpoint:]
            earlier_states = list(self.emotion_history)[:midpoint]

            recent_avg = self._calculate_average_emotion(recent_states)
            earlier_avg = self._calculate_average_emotion(earlier_states)

            # Determine trend
            if recent_avg["confidence"] > earlier_avg["confidence"] + 0.2:
                trend = "improving"
            elif recent_avg["confidence"] < earlier_avg["confidence"] - 0.2:
                trend = "declining"
            else:
                trend = "stable"

            return {
                "trend": trend,
                "recent_emotion": recent_avg,
                "earlier_emotion": earlier_avg,
                "volatility": self._calculate_emotion_volatility()
            }

        except Exception as e:
            self.logger.error(f"Error analyzing emotion trends: {e}")
            return {"trend": "error"}

    def _calculate_emotion_volatility(self) -> float:
        """Calculate how much emotions are changing"""
        try:
            if len(self.emotion_history) < 3:
                return 0.0

            # Calculate standard deviation of confidence levels
            confidences = [state.get("confidence", 0.5) for state in self.emotion_history]
            return statistics.stdev(confidences) if len(confidences) > 1 else 0.0

        except Exception as e:
            self.logger.error(f"Error calculating volatility: {e}")
            return 0.0

    def set_source_weight(self, source: str, weight: float):
        """
        Set the weight for an emotion source

        Args:
            source: Source name ("vocal", "facial", "text")
            weight: New weight (0.0 to 1.0)
        """
        if source in self.source_weights:
            old_weight = self.source_weights[source]
            self.source_weights[source] = max(0.0, min(1.0, weight))

            # Renormalize other weights to maintain total of 1.0
            remaining_weight = 1.0 - self.source_weights[source]
            other_sources = [s for s in self.source_weights.keys() if s != source]

            if other_sources:
                weight_per_source = remaining_weight / len(other_sources)
                for other_source in other_sources:
                    self.source_weights[other_source] = weight_per_source

            self.logger.info(f"Updated {source} weight from {old_weight} to {self.source_weights[source]}")

    def get_emotion_summary(self, time_window_minutes: int = 60) -> Dict[str, Any]:
        """
        Get emotion summary for a time window

        Args:
            time_window_minutes: Time window in minutes

        Returns:
            Emotion summary statistics
        """
        try:
            cutoff_time = time.time() - (time_window_minutes * 60)

            # Filter history within time window
            recent_states = [
                state for state in self.emotion_history
                if state.get("timestamp", 0) >= cutoff_time
            ]

            if not recent_states:
                return {"message": f"No emotion data for last {time_window_minutes} minutes"}

            # Calculate summary statistics
            emotion_counts = defaultdict(int)
            confidence_sum = 0
            category_counts = defaultdict(int)

            for state in recent_states:
                emotion = state.get("overall", "neutral")
                confidence = state.get("confidence", 0.5)
                category = state.get("category", "neutral")

                emotion_counts[emotion] += 1
                category_counts[category] += 1
                confidence_sum += confidence

            # Find dominant emotion and category
            dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])
            dominant_category = max(category_counts.items(), key=lambda x: x[1])

            return {
                "time_window_minutes": time_window_minutes,
                "total_states": len(recent_states),
                "dominant_emotion": dominant_emotion[0],
                "dominant_emotion_count": dominant_emotion[1],
                "dominant_category": dominant_category[0],
                "dominant_category_count": dominant_category[1],
                "average_confidence": confidence_sum / len(recent_states),
                "emotion_distribution": dict(emotion_counts),
                "category_distribution": dict(category_counts)
            }

        except Exception as e:
            self.logger.error(f"Error getting emotion summary: {e}")
            return {"error": str(e)}

    def reset_emotion_state(self):
        """Reset emotion state to neutral"""
        self.current_emotion = {
            "overall": "neutral",
            "confidence": 0.5,
            "sources": {
                "vocal": {"emotion": "neutral", "confidence": 0.0},
                "facial": {"emotion": "neutral", "confidence": 0.0},
                "text": {"emotion": "neutral", "confidence": 0.0}
            },
            "timestamp": time.time()
        }

        self.logger.info("Emotion state reset to neutral")

    def save_emotion_data(self, save_path: str) -> bool:
        """
        Save emotion data for analysis

        Args:
            save_path: Path to save emotion data

        Returns:
            True if successful
        """
        try:
            emotion_data = {
                "current_emotion": self.current_emotion,
                "emotion_history": list(self.emotion_history),
                "source_weights": self.source_weights,
                "summary": self.get_emotion_summary(60),
                "timestamp": time.time()
            }

            import json
            with open(save_path, 'w') as f:
                json.dump(emotion_data, f, indent=2, default=str)

            self.logger.info(f"Emotion data saved to: {save_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error saving emotion data: {e}")
            return False

    def get_adaptive_response_modifiers(self) -> Dict[str, Any]:
        """
        Get response modifiers based on emotional state

        Returns:
            Dictionary of response modifiers for different aspects
        """
        try:
            emotion = self.current_emotion.get("overall", "neutral")
            confidence = self.current_emotion.get("confidence", 0.5)
            category = self._get_emotion_category(emotion)

            modifiers = {
                "tone": "friendly",
                "verbosity": "normal",
                "formality": "casual",
                "enthusiasm": 0.5,
                "empathy": 0.5,
                "patience": 0.5
            }

            # Adjust based on emotion category
            if category == "positive":
                modifiers.update({
                    "tone": "enthusiastic",
                    "enthusiasm": 0.8,
                    "verbosity": "increased"
                })
            elif category == "negative":
                modifiers.update({
                    "tone": "empathetic",
                    "empathy": 0.9,
                    "patience": 0.8,
                    "verbosity": "careful"
                })
            elif category == "surprise":
                modifiers.update({
                    "tone": "curious",
                    "enthusiasm": 0.7,
                    "verbosity": "engaging"
                })

            # Adjust based on confidence
            if confidence < 0.4:
                modifiers.update({
                    "verbosity": "cautious",
                    "formality": "careful"
                })

            return modifiers

        except Exception as e:
            self.logger.error(f"Error getting response modifiers: {e}")
            return {
                "tone": "friendly",
                "verbosity": "normal",
                "formality": "casual"
            }