#!/usr/bin/env python3
"""
Yui - Next-Generation AI Companion
Main Application Entry Point

A proactive, emotionally intelligent desktop companion with deep system integration
Inspired by Marin Kitagawa - cheerful, empathetic, and genuinely curious
"""

import sys
import time
from datetime import datetime
from typing import Optional, Dict

# Core modules
from core import (
    ConfigManager,
    TTSEngine,
    STTEngine,
    LLMEngine,
    EmotionEngine,
    MemoryEngine,
    ProactiveEngine
)

# Skills
from skills import SystemControl, MediaControl, WebSkills

# Vision
from vision import WebcamManager, ScreenAnalyzer, VisualRecognition


class Yui:
    """
    Main Yui application class
    The central "consciousness" that orchestrates all modules
    """
    
    def __init__(self):
        """Initialize Yui and all subsystems"""
        print("🌸 Initializing Yui...")
        
        # Load configuration
        self.config = ConfigManager()
        
        # Initialize memory first (LLM depends on it)
        print("💭 Loading memory systems...")
        self.memory = MemoryEngine(self.config)
        
        # Initialize core engines
        print("🧠 Loading brain (LLM)...")
        self.llm = LLMEngine(self.config, self.memory)
        
        print("👂 Loading ears (Speech-to-Text)...")
        self.stt = STTEngine(self.config)
        
        print("🗣️ Loading voice (Text-to-Speech)...")
        self.tts = TTSEngine(self.config)
        
        print("❤️ Loading heart (Emotion Recognition)...")
        self.emotion = EmotionEngine(self.config)
        
        print("⚡ Loading proactive engine...")
        self.proactive = ProactiveEngine(self.config)
        
        # Initialize skills
        print("🛠️ Loading skills...")
        self.system = SystemControl(self.config)
        self.media = MediaControl(self.config)
        self.web = WebSkills(self.config)
        
        # Initialize vision systems
        print("👁️ Loading vision systems...")
        self.webcam = WebcamManager(self.config)
        self.screen = ScreenAnalyzer(self.config)
        self.vision = VisualRecognition(self.config)
        
        # State
        self.is_running = False
        self.conversation_mode = False
        self.user_name = self.config.get('user.name', 'User')
        
        print("✨ Yui is ready!")
        
        # Generate emotional sounds if needed
        self.tts.generate_emotion_sounds()
    
    def greet_user(self) -> None:
        """Greet the user on startup"""
        current_hour = datetime.now().hour
        
        if current_hour < 12:
            greeting = f"Good morning, {self.user_name}!"
        elif current_hour < 18:
            greeting = f"Good afternoon, {self.user_name}!"
        else:
            greeting = f"Good evening, {self.user_name}!"
        
        greeting += " I'm Yui, your AI companion. I'm here to help you with anything you need!"
        
        self.tts.speak(greeting, emotion='excited')
        
        # Provide usage tips
        tips = f"Say '{self.config.get('audio.wake_word')}' to wake me up, or '{self.config.get('audio.conversation_trigger')}' to have a conversation!"
        self.tts.speak(tips)
    
    def run(self) -> None:
        """Main application loop"""
        self.is_running = True
        
        # Greet user if enabled
        if self.config.get('preferences.auto_greet', True):
            self.greet_user()
        
        # Start screen buffer recording
        self.screen.start_buffer_recording()
        
        try:
            while self.is_running:
                if self.conversation_mode:
                    self._conversation_mode_loop()
                else:
                    self._standard_mode_loop()
        
        except KeyboardInterrupt:
            print("\n👋 Shutting down gracefully...")
        
        finally:
            self.shutdown()
    
    def _standard_mode_loop(self) -> None:
        """
        Standard Mode: Wake word -> single instruction -> back to sleep
        """
        # Listen for wake word
        if self.stt.listen_for_wake_word(timeout=5):
            # Wake word detected!
            self.tts.speak("Yes, master?")
            
            # Listen for command
            text, metadata = self.stt.listen(timeout=10)
            
            if text:
                self._process_command(text, metadata)
    
    def _conversation_mode_loop(self) -> None:
        """
        Conversational Mode: Continuous listening without wake word
        Uses speaker identification to listen only to primary user
        """
        print("💬 Conversation mode active")
        
        # Listen for speech (no wake word needed)
        text, metadata = self.stt.listen(timeout=5)
        
        if text:
            # Check if user wants to exit conversation mode
            if metadata and metadata.get('conversation_mode_deactivated'):
                self.tts.speak("Okay! Going back to standard mode. Just call me if you need anything!")
                self.conversation_mode = False
                self.stt.deactivate_conversation_mode()
                return
            
            self._process_command(text, metadata)
    
    def _process_command(self, text: str, metadata: Optional[Dict] = None) -> None:
        """
        Process user command with full context awareness
        
        Args:
            text: User's speech transcription
            metadata: Additional metadata from STT
        """
        print(f"\n👤 User: {text}")
        
        # Build context from all available sources
        context = self._build_context(text, metadata)
        
        # Check for special commands first
        if self._handle_special_commands(text, context):
            return
        
        # Get LLM response with full context
        response = self.llm.chat(text, context)
        
        # Determine if response requires action
        action_result = self._execute_actions(text, response, context)
        
        # If action was taken, incorporate result into response
        if action_result:
            response = action_result.get('response', response)
        
        # Speak the response with appropriate emotion
        emotion_state = context.get('emotion', 'neutral')
        self.tts.speak(response)
        
        print(f"\n🌸 Yui: {response}\n")
    
    def _build_context(self, text: str, metadata: Optional[Dict] = None) -> Dict:
        """
        Build comprehensive context from all available sources
        
        Returns:
            Context dictionary with all available information
        """
        context = {}
        
        # 1. Emotional state (from hybrid sources)
        audio_path = metadata.get('audio_path') if metadata else None
        
        # Get facial expression
        facial_data = self.webcam.analyze_facial_expression()
        
        # Fuse emotion sources
        emotion, confidence, emotion_scores = self.emotion.analyze_emotion(
            audio_path=audio_path,
            facial_data=facial_data,
            text=text
        )
        
        context['emotion'] = emotion
        context['emotion_confidence'] = confidence
        context['emotion_scores'] = emotion_scores
        context['facial_expression'] = facial_data
        
        # 2. Visual context (screen state)
        screen_context = self.screen.get_screen_context()
        if screen_context.get('available'):
            context['visual_context'] = screen_context
        
        # 3. Current media playing
        current_media = self.media.get_current_media()
        if current_media:
            context['current_media'] = current_media
        
        # 4. Environmental data
        weather = self.web.get_weather()
        if weather:
            context['weather'] = weather
        
        # 5. Time context
        time_info = self.web.get_current_time()
        context['time_of_day'] = time_info
        
        # 6. Location
        context['location'] = self.config.get('user.location')
        
        return context
    
    def _handle_special_commands(self, text: str, context: Dict) -> bool:
        """
        Handle special system commands
        
        Returns:
            True if command was handled, False otherwise
        """
        text_lower = text.lower()
        
        # Conversation mode activation
        if self.config.get('audio.conversation_trigger').lower() in text_lower:
            self.conversation_mode = True
            self.stt.activate_conversation_mode()
            self.tts.speak("Awesome! Let's chat, master! I'm all ears!", emotion='excited')
            return True
        
        # Instant replay
        if any(phrase in text_lower for phrase in ["what was that", "what happened", "did you see"]):
            replay_result = self.screen.analyze_instant_replay(text)
            
            if replay_result['found']:
                matches = replay_result['matches']
                self.tts.speak(f"I saw it! Let me tell you what happened...")
                
                # Describe the most relevant match
                if matches:
                    latest_match = matches[-1]
                    self.tts.speak(f"At {latest_match['timestamp']}, I saw: {latest_match['text'][:200]}")
            else:
                self.tts.speak("I didn't catch anything unusual in the screen buffer, sorry!")
            
            return True
        
        # Memory commands
        if "remember this" in text_lower or "remember that" in text_lower:
            # Extract what to remember
            fact = text.replace("remember this", "").replace("remember that", "").strip()
            self.memory.add_fact('user_notes', datetime.now().isoformat(), fact)
            self.tts.speak("Got it! I'll remember that, master.")
            return True
        
        # Proactive rules management
        if "show my rules" in text_lower or "list rules" in text_lower:
            rules = self.proactive.list_rules()
            if rules:
                self.tts.speak(f"You have {len(rules)} active rules.")
                for rule in rules[:3]:  # Show first 3
                    self.tts.speak(f"{rule.name}: {rule.description}")
            else:
                self.tts.speak("You don't have any proactive rules set up yet.")
            return True
        
        return False
    
    def _execute_actions(self, text: str, response: str, context: Dict) -> Optional[Dict]:
        """
        Execute actions based on user request
        This is where Yui's skills are actually used
        
        Returns:
            Action result dictionary or None
        """
        text_lower = text.lower()
        
        # System Control Actions
        if "open" in text_lower and "application" in text_lower:
            # Extract app name (simplified)
            words = text.split()
            if "open" in words:
                app_idx = words.index("open")
                if app_idx + 1 < len(words):
                    app_name = words[app_idx + 1]
                    if self.system.launch_application(app_name):
                        return {'response': f"Opening {app_name} for you!"}
        
        # Volume Control
        if "volume" in text_lower:
            if "mute" in text_lower:
                self.system.mute_system(True)
                return {'response': "Audio muted!"}
            elif "unmute" in text_lower:
                self.system.mute_system(False)
                return {'response': "Audio unmuted!"}
            elif any(word in text_lower for word in ["set", "change", "adjust"]):
                # Extract volume level (simplified)
                import re
                numbers = re.findall(r'\d+', text)
                if numbers:
                    volume = int(numbers[0])
                    self.system.set_system_volume(volume)
                    return {'response': f"Volume set to {volume}%"}
        
        # Media Control
        if any(word in text_lower for word in ["play", "pause", "next", "previous", "stop"]):
            if "play" in text_lower and "pause" not in text_lower:
                self.media.play_pause()
                return {'response': "Playing!"}
            elif "pause" in text_lower:
                self.media.play_pause()
                return {'response': "Paused!"}
            elif "next" in text_lower:
                self.media.next_track()
                return {'response': "Skipping to next track!"}
            elif "previous" in text_lower:
                self.media.previous_track()
                return {'response': "Going back!"}
            elif "stop" in text_lower:
                self.media.stop_media()
                return {'response': "Stopped!"}
        
        # Weather
        if "weather" in text_lower:
            weather = self.web.get_weather()
            if weather and 'temperature' in weather:
                temp = weather['temperature']
                desc = weather['description']
                return {'response': f"It's {temp}°C and {desc} in {weather['location']}!"}
            elif weather:
                return {'response': weather.get('message', 'Weather data unavailable')}
        
        # Screenshot
        if "screenshot" in text_lower or "capture screen" in text_lower:
            filename = self.system.screenshot()
            if filename:
                return {'response': f"Screenshot saved as {filename}!"}
        
        return None
    
    def shutdown(self) -> None:
        """Graceful shutdown"""
        print("💤 Shutting down Yui...")
        
        # End current memory session
        if self.llm.conversation_history:
            summary = self.llm.summarize_conversation(self.llm.conversation_history)
            self.memory.end_session(summary)
        
        # Stop screen recording
        self.screen.stop_buffer_recording()
        
        # Close webcam
        self.webcam.close_camera()
        
        # Say goodbye
        farewell = f"Goodbye, {self.user_name}! See you soon!"
        self.tts.speak(farewell)
        
        print("👋 Yui has shut down. Goodbye!")


def main():
    """Application entry point"""
    print("""
    ╔════════════════════════════════════════════╗
    ║                                            ║
    ║           🌸 Yui AI Companion 🌸           ║
    ║                                            ║
    ║     Your Cheerful AI Desktop Companion    ║
    ║                                            ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Create and run Yui
    yui = Yui()
    yui.run()


if __name__ == "__main__":
    main()
