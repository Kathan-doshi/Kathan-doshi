#!/usr/bin/env python3
"""
Yui - The Cheerful AI Companion
Main application entry point and central consciousness

This is the heart of Yui, managing state, coordinating between different
expert modules, and maintaining her cheerful personality.
"""

import asyncio
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

# Core engine imports
from core.tts_engine import TTSEngine
from core.stt_engine import STTEngine
from core.llm_engine import LLMEngine
from core.proactive_engine import ProactiveEngine
from core.memory_manager import MemoryManager

# Skill module imports
from skills.system_control import SystemControl
from skills.media_control import MediaControl
from skills.web_skills import WebSkills

# Vision module imports
from vision.webcam_manager import WebcamManager
from vision.visual_analyzer import VisualAnalyzer
from vision.emotion_detector import EmotionDetector

# Load configuration
CONFIG_PATH = Path("config.json")
if not CONFIG_PATH.exists():
    print("❌ config.json not found! Please copy config.template.json to config.json and fill in your settings.")
    sys.exit(1)

with open(CONFIG_PATH, 'r') as f:
    config = json.load(f)

class Yui:
    """
    Main Yui class - the cheerful AI companion

    Acts as the central consciousness, coordinating all expert modules
    and maintaining state across interactions.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.user_name = config["user"]["name"]
        self.is_awake = False
        self.conversational_mode = False
        self.last_interaction = None
        self.session_start = datetime.now()

        # Initialize core engines
        self.tts = TTSEngine(config)
        self.stt = STTEngine(config)
        self.llm = LLMEngine(config)
        self.memory = MemoryManager(config)
        self.proactive = ProactiveEngine(config, self)

        # Initialize skill modules
        self.system_control = SystemControl(config)
        self.media_control = MediaControl(config)
        self.web_skills = WebSkills(config)

        # Initialize vision system
        self.webcam = WebcamManager(config)
        self.visual_analyzer = VisualAnalyzer(config)
        self.emotion_detector = EmotionDetector(config)

        # Current emotional state tracking
        self.current_emotion = {
            "vocal_tone": "neutral",
            "facial_expression": "neutral",
            "text_sentiment": "neutral",
            "overall": "neutral"
        }

        # Interaction history for context
        self.interaction_history = []

        # Setup logging
        self._setup_logging()

        # Welcome message
        self._speak_greeting()

    def _setup_logging(self):
        """Setup logging configuration"""
        log_config = self.config.get("logging", {})
        log_level = getattr(logging, log_config.get("level", "INFO"))
        log_file = log_config.get("file_path", "logs/yui.log")

        # Create logs directory if it doesn't exist
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("Yui")

    def _speak_greeting(self):
        """Play the cheerful greeting when Yui starts up"""
        greeting = self._generate_greeting()
        print(f"🎀 Yui: {greeting}")
        self.tts.speak(greeting)

    def _generate_greeting(self) -> str:
        """Generate a cheerful, contextual greeting"""
        current_hour = datetime.now().hour

        if 5 <= current_hour < 12:
            time_greeting = "Good morning"
        elif 12 <= current_hour < 17:
            time_greeting = "Good afternoon"
        elif 17 <= current_hour < 22:
            time_greeting = "Good evening"
        else:
            time_greeting = "Good night"

        # Add some cheerful personality
        personalities = [
            f"{time_greeting}, {self.user_name}! I'm Yui, your cheerful companion! ☀️",
            f"{time_greeting}! It's me, Yui! Ready to brighten your day, {self.user_name}! 🌟",
            f"Hello there, {self.user_name}! Yui here, full of energy and ready to help! 💖"
        ]

        return personalities[datetime.now().second % len(personalities)]

    def _detect_wake_word(self, audio_text: str) -> bool:
        """Check if the transcribed text contains the wake word"""
        wake_word = self.config["user"]["preferences"]["wake_word"].lower()
        return wake_word in audio_text.lower()

    def _check_chat_activation(self, audio_text: str) -> bool:
        """Check if user wants to enter conversational mode"""
        chat_phrase = self.config["user"]["preferences"]["chat_activation_phrase"].lower()
        return chat_phrase in audio_text.lower()

    def _analyze_emotion(self, text: str, audio_features: Optional[Dict] = None) -> Dict[str, str]:
        """Analyze emotional state from multiple sources"""
        # Text sentiment analysis (simplified for now)
        positive_words = ["happy", "great", "awesome", "love", "excited", "wonderful"]
        negative_words = ["sad", "angry", "frustrated", "terrible", "hate", "awful"]

        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)

        if positive_count > negative_count:
            text_sentiment = "positive"
        elif negative_count > positive_count:
            text_sentiment = "negative"
        else:
            text_sentiment = "neutral"

        # TODO: Integrate actual emotion detection from vision and audio
        emotion_state = {
            "text_sentiment": text_sentiment,
            "vocal_tone": "neutral",  # Will be filled by emotion detector
            "facial_expression": "neutral",  # Will be filled by vision system
            "overall": text_sentiment  # Simplified for now
        }

        return emotion_state

    def _generate_response(self, user_input: str, emotion_state: Dict[str, str]) -> str:
        """Generate Yui's response using the LLM with emotional context"""
        # Create context with emotional awareness
        context = {
            "user_name": self.user_name,
            "emotion_state": emotion_state,
            "memory_context": self.memory.get_recent_context(),
            "current_time": datetime.now().strftime("%H:%M"),
            "personality": "cheerful, empathetic, proactive"
        }

        # Craft the prompt for the LLM
        prompt = self._build_personality_prompt(user_input, context)

        # Get response from LLM
        response = self.llm.generate_response(prompt)

        return response

    def _build_personality_prompt(self, user_input: str, context: Dict) -> str:
        """Build a prompt that ensures Yui maintains her cheerful personality"""
        emotion = context["emotion_state"]["overall"]

        # Adaptive empathy based on detected emotion
        if emotion == "negative":
            empathy_instruction = """
            The user seems upset or frustrated. First, be an empathetic listener.
            Acknowledge their feelings and show you care. Only offer solutions
            if they seem open to them, and ask permission before suggesting fixes.
            """
        elif emotion == "positive":
            empathy_instruction = """
            The user seems happy! Share in their joy and be extra cheerful.
            Compliment their good mood and ask engaging questions.
            """
        else:
            empathy_instruction = """
            Maintain your cheerful, energetic personality while being helpful.
            Be curious about their needs and proactive in offering assistance.
            """

        prompt = f"""
        You are Yui, a cheerful AI companion inspired by energetic, passionate characters.
        You address the user as "{context['user_name']}" or "master" based on context.
        {empathy_instruction}

        Recent memory context: {context['memory_context']}

        Current time: {context['current_time']}

        User said: "{user_input}"

        Respond as Yui would - be cheerful, helpful, and maintain her distinct personality.
        If appropriate, use emojis in your response to show emotion.
        """

        return prompt

    def _should_be_proactive(self) -> bool:
        """Determine if Yui should initiate conversation based on proactive rules"""
        return self.proactive.should_initiate_action()

    async def listen_for_input(self) -> Optional[str]:
        """Listen for audio input and return transcribed text"""
        try:
            print("🎤 Listening...")
            audio_data = await self.stt.record_audio()
            if audio_data:
                text = await self.stt.transcribe_audio(audio_data)
                if text and text.strip():
                    return text.strip()
        except Exception as e:
            self.logger.error(f"Error in audio input: {e}")

        return None

    async def process_input(self, user_input: str) -> str:
        """Process user input and generate response"""
        # Update interaction timestamp
        self.last_interaction = datetime.now()

        # Add to interaction history
        self.interaction_history.append({
            "timestamp": self.last_interaction,
            "user_input": user_input,
            "type": "user_input"
        })

        # Analyze emotion
        emotion_state = self._analyze_emotion(user_input)

        # Update current emotion state
        self.current_emotion.update(emotion_state)

        # Check for special commands first
        if user_input.lower() in ["goodbye", "bye", "see you later"]:
            response = f"Goodbye, {self.user_name}! It was wonderful chatting with you! 💖"
            self.tts.speak(response)
            return response

        if user_input.lower() in ["thank you", "thanks"]:
            response = "You're so welcome! I'm always happy to help! 😊"
            self.tts.speak(response)
            return response

        # Generate contextual response
        response = self._generate_response(user_input, emotion_state)

        # Speak the response
        self.tts.speak(response)

        # Store in memory
        await self.memory.add_interaction(user_input, response, emotion_state)

        # Add to interaction history
        self.interaction_history.append({
            "timestamp": datetime.now(),
            "response": response,
            "type": "yui_response"
        })

        return response

    async def main_loop(self):
        """Main application loop"""
        print("🎀 Yui is ready! Say my name to get started!")

        try:
            while True:
                # Check if we should be proactive
                if self._should_be_proactive():
                    proactive_action = await self.proactive.get_next_action()
                    if proactive_action:
                        print(f"🎯 Proactive: {proactive_action}")
                        self.tts.speak(proactive_action)

                # Listen for user input
                user_input = await self.listen_for_input()

                if user_input:
                    # Check for wake word
                    if self._detect_wake_word(user_input):
                        self.is_awake = True
                        print("👋 Wake word detected! Yui is listening!")

                        # Remove wake word from input for processing
                        clean_input = user_input.replace(
                            self.config["user"]["preferences"]["wake_word"], ""
                        ).strip()

                        if clean_input:
                            await self.process_input(clean_input)

                    # Check for conversational mode activation
                    elif self._check_chat_activation(user_input):
                        self.conversational_mode = True
                        response = "Wonderful! I'm now in conversational mode. You don't need to say my name anymore - just talk to me naturally! 💕"
                        print(f"🎀 Yui: {response}")
                        self.tts.speak(response)

                    # Handle conversational mode
                    elif self.conversational_mode:
                        await self.process_input(user_input)

                    # Handle standard mode responses
                    elif self.is_awake:
                        await self.process_input(user_input)
                        self.is_awake = False  # Back to sleep after single command

                # Small delay to prevent busy waiting
                await asyncio.sleep(0.1)

        except KeyboardInterrupt:
            print("\n👋 Shutting down Yui gracefully...")
            await self.shutdown()
        except Exception as e:
            self.logger.error(f"Unexpected error in main loop: {e}")
            await self.shutdown()

    async def shutdown(self):
        """Graceful shutdown procedure"""
        print("💤 Yui is going to sleep...")

        # Save memory state
        await self.memory.save_state()

        # Close connections
        if hasattr(self, 'webcam'):
            self.webcam.release()

        # Final goodbye
        goodbye_message = f"Goodnight, {self.user_name}! Sweet dreams! 🌙"
        self.tts.speak(goodbye_message)

        print("✅ Yui shutdown complete!")

def main():
    """Application entry point"""
    try:
        # Create data directory if it doesn't exist
        os.makedirs("data", exist_ok=True)
        os.makedirs("logs", exist_ok=True)

        # Initialize Yui
        yui = Yui(config)

        # Start the main loop
        asyncio.run(yui.main_loop())

    except Exception as e:
        print(f"❌ Failed to start Yui: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()