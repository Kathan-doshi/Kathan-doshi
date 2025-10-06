#!/usr/bin/env python3
"""
Yui AI Companion - Main Application
The central consciousness that orchestrates all of Yui's capabilities.

Inspired by Marin Kitagawa from "My Dress-Up Darling" - cheerful, empathetic, and genuinely caring.
"""

import logging
import signal
import sys
import time
import threading
from datetime import datetime
from typing import Dict, Any, Optional

# Core imports
from core import (
    ConfigManager, LLMEngine, TTSEngine, STTEngine, 
    EmotionEngine, MemoryManager, ProactiveEngine, PersonalityCore
)

# Vision imports
from vision import WebcamManager, OCREngine

# Skills imports (will be created)
from skills import SkillManager

class YuiCompanion:
    """
    Yui - The Cheerful AI Companion
    
    A proactive, emotionally intelligent desktop companion that goes beyond simple task assistance.
    She learns, remembers, and genuinely cares about her user's wellbeing.
    """
    
    def __init__(self):
        # Initialize logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("🌸 Initializing Yui - Your Cheerful AI Companion 🌸")
        
        # Core components
        self.config = None
        self.llm = None
        self.tts = None
        self.stt = None
        self.emotion = None
        self.memory = None
        self.personality = None
        self.proactive = None
        
        # Vision components
        self.webcam = None
        self.ocr = None
        
        # Skills
        self.skills = None
        
        # State management
        self.is_running = False
        self.conversation_mode = False
        self.current_user_emotion = {'primary_emotion': 'neutral', 'confidence': 0.0}
        
        # Interaction tracking
        self.last_interaction_time = None
        self.interaction_count = 0
        
        # Initialize all components
        self._initialize_components()
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self.logger.info("✨ Yui is ready to be your companion! ✨")
    
    def _setup_logging(self) -> None:
        """Set up logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('yui.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def _initialize_components(self) -> None:
        """Initialize all of Yui's components"""
        try:
            # Core configuration
            self.config = ConfigManager()
            
            # Personality core (needs to be early for other components)
            self.personality = PersonalityCore(self.config)
            
            # Memory system
            self.memory = MemoryManager(self.config)
            
            # Language and communication
            self.llm = LLMEngine(self.config)
            self.tts = TTSEngine(self.config)
            self.stt = STTEngine(self.config)
            
            # Emotion recognition
            self.emotion = EmotionEngine(self.config)
            
            # Vision system
            self.webcam = WebcamManager(self.config)
            self.ocr = OCREngine(self.config)
            
            # Skills system
            self.skills = SkillManager(self.config)
            
            # Proactive behaviors
            self.proactive = ProactiveEngine(self.config, self.personality)
            
            # Set up callbacks and connections
            self._setup_callbacks()
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing components: {e}")
            raise
    
    def _setup_callbacks(self) -> None:
        """Set up callbacks between components"""
        try:
            # STT callbacks
            self.stt.set_wake_word_callback(self._handle_wake_word)
            self.stt.set_speech_callback(self._handle_speech_input)
            self.stt.set_conversation_mode_callback(self._handle_conversation_mode_change)
            
            # Proactive engine callbacks
            self.proactive.set_message_callback(self._handle_proactive_message)
            self.proactive.set_action_callback(self._handle_proactive_action)
            
            # OCR callbacks for error detection
            self.ocr.set_text_change_callback(self._handle_screen_text_change)
            
            self.logger.info("Callbacks configured successfully")
            
        except Exception as e:
            self.logger.error(f"Error setting up callbacks: {e}")
    
    def start(self) -> None:
        """Start Yui and begin listening"""
        try:
            self.is_running = True
            
            # Start core services
            self.stt.start_listening()
            self.webcam.start_capture()
            self.ocr.start_screen_monitoring()
            
            # Send initial greeting
            self._send_initial_greeting()
            
            self.logger.info("🎉 Yui is now active and listening!")
            
            # Main loop
            self._main_loop()
            
        except Exception as e:
            self.logger.error(f"Error starting Yui: {e}")
            self.shutdown()
    
    def _send_initial_greeting(self) -> None:
        """Send initial greeting message"""
        try:
            user_name = self.config.get_user_name()
            current_hour = datetime.now().hour
            
            # Generate contextual greeting
            greeting_context = {
                'type': 'greeting',
                'time_context': {'hour': current_hour},
                'user_emotion': self.current_user_emotion
            }
            
            greeting = self.personality.generate_proactive_message(greeting_context)
            
            if greeting:
                self.tts.speak(greeting, emotion='excited')
            else:
                # Fallback greeting
                address = self.personality.get_appropriate_address('casual')
                fallback_greeting = f"Hello {address}! I'm Yui, your AI companion. I'm so excited to meet you!"
                self.tts.speak(fallback_greeting, emotion='excited')
            
        except Exception as e:
            self.logger.error(f"Error sending initial greeting: {e}")
    
    def _main_loop(self) -> None:
        """Main application loop"""
        while self.is_running:
            try:
                # Update user activity for proactive engine
                if self.last_interaction_time:
                    self.proactive.update_user_interaction()
                
                # Check system status periodically
                self._periodic_system_check()
                
                # Sleep to prevent excessive CPU usage
                time.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                time.sleep(5)
    
    def _periodic_system_check(self) -> None:
        """Perform periodic system health checks"""
        try:
            # Check if LLM is still accessible
            if not self.llm.check_ollama_connection():
                self.logger.warning("LLM connection lost")
            
            # Check memory usage and cleanup if needed
            memory_stats = self.memory.get_memory_statistics()
            if memory_stats.get('total_conversations', 0) > 10000:
                self.logger.info("Large conversation history detected - consider cleanup")
            
        except Exception as e:
            self.logger.error(f"Error in periodic system check: {e}")
    
    def _handle_wake_word(self, wake_word: str) -> None:
        """Handle wake word detection"""
        try:
            self.logger.info(f"Wake word detected: {wake_word}")
            self.last_interaction_time = datetime.now()
            self.interaction_count += 1
            
            # Quick acknowledgment sound or brief response
            if not self.tts.is_currently_speaking():
                acknowledgments = ["Yes?", "I'm here!", "How can I help?", "What's up?"]
                import random
                response = random.choice(acknowledgments)
                self.tts.speak(response, priority=True)
            
        except Exception as e:
            self.logger.error(f"Error handling wake word: {e}")
    
    def _handle_speech_input(self, user_input: str) -> None:
        """Handle speech input from user"""
        try:
            self.logger.info(f"User said: {user_input}")
            self.last_interaction_time = datetime.now()
            
            # Start conversation if not already started
            if not self.memory.current_conversation_id:
                self.memory.start_conversation()
            
            # Process the input
            self._process_user_input(user_input)
            
        except Exception as e:
            self.logger.error(f"Error handling speech input: {e}")
            self.tts.speak("I'm sorry, I had trouble understanding that. Could you try again?")
    
    def _process_user_input(self, user_input: str) -> None:
        """Process user input through the full pipeline"""
        try:
            # Analyze user's emotional state
            emotion_results = self._analyze_user_emotion(user_input)
            
            # Get relevant context from memory
            memory_context = self._gather_memory_context(user_input)
            
            # Check if this is a skill request
            skill_response = self.skills.process_request(user_input)
            
            if skill_response and skill_response.get('handled', False):
                # Skill handled the request
                response = skill_response.get('response', 'Done!')
                
                # Adapt response to user's emotion
                adapted_response = self.personality.adapt_response_to_emotion(
                    response, emotion_results
                )
                
                self.tts.speak(adapted_response)
                
            else:
                # Generate LLM response
                full_context = {
                    'emotion': emotion_results,
                    'memory_facts': memory_context.get('relevant_facts', []),
                    'current_activity': self._get_current_activity_context(),
                    'time_context': self._get_time_context(),
                    'environment': self._get_environment_context()
                }
                
                llm_response = self.llm.generate_response(user_input, full_context)
                
                # Adapt response to user's emotion
                adapted_response = self.personality.adapt_response_to_emotion(
                    llm_response, emotion_results
                )
                
                # Speak the response
                emotion_name = emotion_results.get('primary_emotion', 'neutral')
                emotion_for_tts = None
                
                if emotion_name in ['sad', 'angry', 'fear']:
                    emotion_for_tts = 'gentle'
                elif emotion_name == 'happy':
                    emotion_for_tts = 'excited'
                
                self.tts.speak(adapted_response, emotion=emotion_for_tts)
            
            # Update memory with this interaction
            self._update_memory(user_input, adapted_response, emotion_results)
            
            # Update personality based on interaction
            self.personality.update_mood({
                'user_emotion': emotion_results,
                'success': True
            })
            
        except Exception as e:
            self.logger.error(f"Error processing user input: {e}")
            self.tts.speak("I'm having trouble thinking right now. Give me a moment to collect myself.")
    
    def _analyze_user_emotion(self, user_input: str) -> Dict[str, Any]:
        """Analyze user's emotional state from multiple sources"""
        try:
            # Text sentiment analysis
            text_emotion = self.emotion.analyze_text_sentiment(user_input)
            
            # Get facial emotion if available
            facial_emotion = self.emotion.get_current_facial_emotion()
            
            # TODO: Add speech emotion analysis when audio is available
            speech_emotion = None
            
            # Fuse emotions
            fused_emotion = self.emotion.fuse_emotions(
                speech_emotion=speech_emotion,
                facial_emotion=facial_emotion,
                text_emotion=text_emotion
            )
            
            # Update current user emotion
            self.current_user_emotion = fused_emotion
            
            return fused_emotion
            
        except Exception as e:
            self.logger.error(f"Error analyzing user emotion: {e}")
            return {'primary_emotion': 'neutral', 'confidence': 0.0}
    
    def _gather_memory_context(self, user_input: str) -> Dict[str, Any]:
        """Gather relevant context from memory"""
        try:
            # Get relevant facts
            relevant_facts = self.memory.get_relevant_facts_for_context(user_input)
            
            # Get recent conversation context
            conversation_context = self.memory.get_conversation_context()
            
            return {
                'relevant_facts': relevant_facts,
                'conversation_context': conversation_context
            }
            
        except Exception as e:
            self.logger.error(f"Error gathering memory context: {e}")
            return {'relevant_facts': [], 'conversation_context': []}
    
    def _get_current_activity_context(self) -> str:
        """Get context about user's current activity"""
        # This could be enhanced with actual activity detection
        return "using computer"
    
    def _get_time_context(self) -> str:
        """Get time-based context"""
        now = datetime.now()
        hour = now.hour
        
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"
    
    def _get_environment_context(self) -> Dict[str, Any]:
        """Get environmental context (weather, etc.)"""
        # Placeholder for environmental data
        # Could integrate with weather APIs, etc.
        return {}
    
    def _update_memory(self, user_input: str, yui_response: str, emotion_context: Dict[str, Any]) -> None:
        """Update memory with the current interaction"""
        try:
            # Generate conversation summary
            conversation_text = f"User: {user_input}\nYui: {yui_response}"
            summary = self.llm.summarize_conversation(conversation_text)
            
            # Add to conversation journal
            self.memory.add_conversation_entry(
                user_input=user_input,
                yui_response=yui_response,
                emotion_context=emotion_context,
                summary=summary
            )
            
            # Extract and store new user facts
            new_facts = self.llm.extract_user_facts(conversation_text)
            for fact in new_facts:
                self.memory.add_user_fact(fact)
            
        except Exception as e:
            self.logger.error(f"Error updating memory: {e}")
    
    def _handle_conversation_mode_change(self, enabled: bool) -> None:
        """Handle conversation mode changes"""
        try:
            self.conversation_mode = enabled
            
            if enabled:
                self.logger.info("Entering conversation mode")
                self.tts.speak("Great! I'm ready to chat. No need for wake words now - just talk to me!", priority=True)
            else:
                self.logger.info("Exiting conversation mode")
                self.tts.speak("Okay, I'll go back to listening for wake words. Just say my name when you need me!", priority=True)
                self.memory.end_conversation()
            
        except Exception as e:
            self.logger.error(f"Error handling conversation mode change: {e}")
    
    def _handle_proactive_message(self, message: str) -> None:
        """Handle proactive messages from the proactive engine"""
        try:
            self.logger.info(f"Proactive message: {message}")
            
            # Check if user is likely to be available
            if self._is_user_likely_available():
                self.tts.speak(message, emotion='gentle')
            else:
                self.logger.info("User seems busy - deferring proactive message")
            
        except Exception as e:
            self.logger.error(f"Error handling proactive message: {e}")
    
    def _handle_proactive_action(self, action: str, params: Dict[str, Any]) -> None:
        """Handle proactive actions"""
        try:
            self.logger.info(f"Proactive action: {action} with params: {params}")
            
            # Execute the action through skills system
            self.skills.execute_action(action, params)
            
        except Exception as e:
            self.logger.error(f"Error handling proactive action: {e}")
    
    def _handle_screen_text_change(self, ocr_result: Dict[str, Any]) -> None:
        """Handle screen text changes detected by OCR"""
        try:
            if ocr_result.get('analysis', {}).get('has_errors', False):
                self.logger.info("Error detected on screen")
                
                # Only offer help if user seems to need it
                if self._should_offer_error_help():
                    error_help_message = "I noticed there might be an error on your screen. Would you like me to take a look and help?"
                    self.tts.speak(error_help_message, priority=False)
            
        except Exception as e:
            self.logger.error(f"Error handling screen text change: {e}")
    
    def _is_user_likely_available(self) -> bool:
        """Determine if user is likely available for interaction"""
        # Simple heuristic - can be enhanced
        if self.last_interaction_time:
            time_since_interaction = (datetime.now() - self.last_interaction_time).total_seconds()
            return time_since_interaction < 300  # 5 minutes
        return True
    
    def _should_offer_error_help(self) -> bool:
        """Determine if Yui should offer help with detected errors"""
        # Only offer help occasionally to avoid being annoying
        import random
        return random.random() < 0.3  # 30% chance
    
    def _signal_handler(self, signum, frame) -> None:
        """Handle shutdown signals gracefully"""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.shutdown()
    
    def shutdown(self) -> None:
        """Gracefully shutdown Yui"""
        try:
            self.logger.info("🌸 Yui is saying goodbye... 🌸")
            
            # Send farewell message
            if self.tts and not self.tts.is_currently_speaking():
                farewell_messages = [
                    "Goodbye! I had such a wonderful time with you today!",
                    "See you later! Take care of yourself!",
                    "Until next time! You're amazing!",
                    "Bye bye! I'll miss our chats!"
                ]
                import random
                farewell = random.choice(farewell_messages)
                self.tts.speak_immediately(farewell)
                
                # Wait for farewell to finish
                while self.tts.is_currently_speaking():
                    time.sleep(0.1)
            
            self.is_running = False
            
            # Cleanup all components
            if self.stt:
                self.stt.cleanup()
            if self.tts:
                self.tts.cleanup()
            if self.webcam:
                self.webcam.cleanup()
            if self.ocr:
                self.ocr.cleanup()
            if self.emotion:
                self.emotion.cleanup()
            if self.memory:
                self.memory.cleanup()
            if self.proactive:
                self.proactive.cleanup()
            
            self.logger.info("✨ Yui has shut down successfully. Thank you for being such a wonderful friend! ✨")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")
        finally:
            sys.exit(0)

def main():
    """Main entry point"""
    try:
        print("🌸 Starting Yui - Your Cheerful AI Companion 🌸")
        print("Inspired by the energy and warmth of Marin Kitagawa")
        print("Press Ctrl+C to exit gracefully\n")
        
        # Create and start Yui
        yui = YuiCompanion()
        yui.start()
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error starting Yui: {e}")
        logging.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()