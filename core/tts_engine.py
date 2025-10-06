"""
Text-to-Speech Engine for Yui AI Companion
Handles speech synthesis using Piper TTS for natural, offline voice generation.
"""

import subprocess
import tempfile
import os
import pygame
import logging
from typing import Optional, Dict, Any
import threading
import queue
import time

class TTSEngine:
    """Manages text-to-speech synthesis using Piper TTS"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # TTS configuration
        self.voice_model = self.config.get('models.tts.voice_model', 'assets/voices/en_US-lessac-medium.onnx')
        self.speed = self.config.get('models.tts.speed', 1.0)
        self.volume = self.config.get('models.tts.volume', 0.8)
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Speech queue for managing multiple TTS requests
        self.speech_queue = queue.Queue()
        self.is_speaking = False
        self.speech_thread = None
        self.stop_speaking = threading.Event()
        
        # Start the speech processing thread
        self._start_speech_thread()
        
        # Emotional expressions and sounds
        self.emotional_sounds = {
            'chuckle': 'sounds/chuckle.wav',
            'sigh': 'sounds/sigh.wav',
            'gasp': 'sounds/gasp.wav',
            'hmm': 'sounds/hmm.wav',
            'excited': 'sounds/excited.wav'
        }
        
        self._verify_setup()
    
    def _verify_setup(self) -> None:
        """Verify that Piper TTS is properly set up"""
        try:
            # Check if piper executable is available
            result = subprocess.run(['piper', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            self.logger.info(f"Piper TTS version: {result.stdout.strip()}")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.logger.warning("Piper TTS not found. Please install Piper TTS for voice synthesis.")
        
        # Check if voice model exists
        if not os.path.exists(self.voice_model):
            self.logger.warning(f"Voice model not found: {self.voice_model}")
            self.logger.info("Please download a Piper voice model and update the config.")
    
    def speak(self, text: str, priority: bool = False, emotion: Optional[str] = None) -> None:
        """
        Add text to speech queue
        
        Args:
            text: Text to synthesize and speak
            priority: If True, add to front of queue
            emotion: Optional emotion to add before speaking (chuckle, sigh, etc.)
        """
        if not text.strip():
            return
        
        speech_item = {
            'text': text,
            'emotion': emotion,
            'timestamp': time.time()
        }
        
        if priority:
            # Create a new queue with this item first
            temp_queue = queue.Queue()
            temp_queue.put(speech_item)
            
            # Add existing items back
            while not self.speech_queue.empty():
                try:
                    temp_queue.put(self.speech_queue.get_nowait())
                except queue.Empty:
                    break
            
            self.speech_queue = temp_queue
        else:
            self.speech_queue.put(speech_item)
        
        self.logger.debug(f"Added to speech queue: {text[:50]}...")
    
    def speak_immediately(self, text: str, emotion: Optional[str] = None) -> None:
        """
        Interrupt current speech and speak immediately
        
        Args:
            text: Text to speak
            emotion: Optional emotion to play before speaking
        """
        self.stop_current_speech()
        self.speak(text, priority=True, emotion=emotion)
    
    def _start_speech_thread(self) -> None:
        """Start the background thread for processing speech queue"""
        self.speech_thread = threading.Thread(target=self._process_speech_queue, daemon=True)
        self.speech_thread.start()
        self.logger.info("Speech processing thread started")
    
    def _process_speech_queue(self) -> None:
        """Process speech queue in background thread"""
        while True:
            try:
                # Get next speech item (blocking)
                speech_item = self.speech_queue.get(timeout=1)
                
                if self.stop_speaking.is_set():
                    self.stop_speaking.clear()
                    continue
                
                self.is_speaking = True
                
                # Play emotional sound if specified
                if speech_item['emotion'] and speech_item['emotion'] in self.emotional_sounds:
                    self._play_sound_file(self.emotional_sounds[speech_item['emotion']])
                
                # Synthesize and play speech
                self._synthesize_and_play(speech_item['text'])
                
                self.is_speaking = False
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error in speech processing: {e}")
                self.is_speaking = False
    
    def _synthesize_and_play(self, text: str) -> None:
        """Synthesize text to speech and play the audio"""
        try:
            # Create temporary file for audio output
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_audio_path = temp_file.name
            
            # Prepare text for Piper (clean up and add SSML if needed)
            cleaned_text = self._prepare_text_for_synthesis(text)
            
            # Run Piper TTS synthesis
            piper_cmd = [
                'piper',
                '--model', self.voice_model,
                '--output_file', temp_audio_path,
                '--length_scale', str(1.0 / self.speed)  # Piper uses length_scale for speed
            ]
            
            # Pass text via stdin
            result = subprocess.run(
                piper_cmd,
                input=cleaned_text,
                text=True,
                capture_output=True,
                timeout=30
            )
            
            if result.returncode != 0:
                self.logger.error(f"Piper TTS failed: {result.stderr}")
                return
            
            # Play the generated audio
            self._play_audio_file(temp_audio_path)
            
            # Clean up temporary file
            os.unlink(temp_audio_path)
            
        except subprocess.TimeoutExpired:
            self.logger.error("Piper TTS synthesis timed out")
        except Exception as e:
            self.logger.error(f"Error in speech synthesis: {e}")
    
    def _prepare_text_for_synthesis(self, text: str) -> str:
        """Prepare text for optimal speech synthesis"""
        # Remove or replace problematic characters
        text = text.replace('*', '')  # Remove markdown emphasis
        text = text.replace('_', '')  # Remove markdown emphasis
        text = text.replace('#', '')  # Remove markdown headers
        
        # Add pauses for better speech flow
        text = text.replace('...', '... ')
        text = text.replace('!', '! ')
        text = text.replace('?', '? ')
        
        # Handle abbreviations and special cases
        replacements = {
            'AI': 'A I',
            'PC': 'P C',
            'UI': 'U I',
            'API': 'A P I',
            'URL': 'U R L',
            'HTTP': 'H T T P',
            'JSON': 'J S O N'
        }
        
        for abbrev, replacement in replacements.items():
            text = text.replace(abbrev, replacement)
        
        return text
    
    def _play_audio_file(self, file_path: str) -> None:
        """Play an audio file using pygame"""
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            
            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                if self.stop_speaking.is_set():
                    pygame.mixer.music.stop()
                    break
                time.sleep(0.1)
                
        except Exception as e:
            self.logger.error(f"Error playing audio file: {e}")
    
    def _play_sound_file(self, file_path: str) -> None:
        """Play a sound effect file"""
        try:
            if os.path.exists(file_path):
                sound = pygame.mixer.Sound(file_path)
                sound.set_volume(self.volume * 0.8)  # Slightly quieter for sound effects
                sound.play()
                
                # Wait for sound to finish
                while pygame.mixer.get_busy():
                    if self.stop_speaking.is_set():
                        pygame.mixer.stop()
                        break
                    time.sleep(0.05)
            else:
                self.logger.warning(f"Sound file not found: {file_path}")
        except Exception as e:
            self.logger.error(f"Error playing sound file: {e}")
    
    def stop_current_speech(self) -> None:
        """Stop current speech and clear queue"""
        self.stop_speaking.set()
        pygame.mixer.music.stop()
        pygame.mixer.stop()
        
        # Clear the queue
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
        
        self.is_speaking = False
        self.logger.info("Speech stopped and queue cleared")
    
    def is_currently_speaking(self) -> bool:
        """Check if TTS is currently speaking"""
        return self.is_speaking or pygame.mixer.music.get_busy()
    
    def get_queue_size(self) -> int:
        """Get the number of items in the speech queue"""
        return self.speech_queue.qsize()
    
    def set_volume(self, volume: float) -> None:
        """Set the TTS volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.volume)
        self.config.set('models.tts.volume', self.volume)
    
    def set_speed(self, speed: float) -> None:
        """Set the TTS speed multiplier"""
        self.speed = max(0.5, min(2.0, speed))  # Limit speed range
        self.config.set('models.tts.speed', self.speed)
    
    def generate_emotional_sound(self, emotion: str, text: str) -> None:
        """Generate and cache emotional sounds for future use"""
        # This could be expanded to generate custom emotional expressions
        # using different TTS parameters or pre-recorded sounds
        emotional_texts = {
            'chuckle': '*chuckles softly*',
            'sigh': '*sighs*',
            'gasp': '*gasps*',
            'hmm': 'hmm...',
            'excited': 'Oh!'
        }
        
        if emotion in emotional_texts:
            # Generate the sound file if it doesn't exist
            sound_path = self.emotional_sounds.get(emotion)
            if sound_path and not os.path.exists(sound_path):
                os.makedirs(os.path.dirname(sound_path), exist_ok=True)
                # Use faster, more expressive settings for emotional sounds
                # This would be implemented with specific Piper parameters
                pass
    
    def cleanup(self) -> None:
        """Clean up resources"""
        self.stop_current_speech()
        pygame.mixer.quit()
        self.logger.info("TTS Engine cleaned up")