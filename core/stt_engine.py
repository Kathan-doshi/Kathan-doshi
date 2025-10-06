"""
Speech-to-Text Engine using OpenAI Whisper
Provides high-accuracy transcription with speaker identification
"""
import whisper
import numpy as np
import pyaudio
import wave
from pathlib import Path
from typing import Optional, Tuple
import speech_recognition as sr
from datetime import datetime


class STTEngine:
    """
    Handles speech-to-text conversion using OpenAI's Whisper model
    Supports wake word detection and continuous listening modes
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.model_size = self.config.get('models.whisper.model_size', 'base')
        self.language = self.config.get('models.whisper.language', 'en')
        
        # Load Whisper model
        print(f"Loading Whisper {self.model_size} model...")
        self.model = whisper.load_model(self.model_size)
        print("Whisper model loaded successfully!")
        
        # Audio configuration
        self.sample_rate = self.config.get('audio.sample_rate', 16000)
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = self.config.get('audio.energy_threshold', 300)
        
        # Wake word settings
        self.wake_word = self.config.get('audio.wake_word', 'hey yui').lower()
        self.conversation_trigger = self.config.get('audio.conversation_trigger', "let's chat").lower()
        self.exit_phrase = self.config.get('audio.exit_conversation', "that's all").lower()
        
        # State
        self.is_listening = False
        self.conversation_mode = False
    
    def listen_for_wake_word(self, timeout: Optional[float] = None) -> bool:
        """
        Listen for the wake word
        
        Args:
            timeout: Maximum time to wait (None for infinite)
        
        Returns:
            True if wake word detected, False otherwise
        """
        try:
            with sr.Microphone(sample_rate=self.sample_rate) as source:
                print("Listening for wake word...")
                
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=3)
                
                # Save to temporary file for Whisper
                temp_path = Path("sounds/temp_wake.wav")
                with open(temp_path, "wb") as f:
                    f.write(audio.get_wav_data())
                
                # Transcribe with Whisper
                result = self.model.transcribe(str(temp_path), language=self.language)
                transcription = result["text"].lower().strip()
                
                print(f"Heard: {transcription}")
                
                # Check for wake word
                if self.wake_word in transcription:
                    return True
                
                return False
                
        except sr.WaitTimeoutError:
            return False
        except Exception as e:
            print(f"Wake word detection error: {e}")
            return False
    
    def listen(self, timeout: Optional[float] = 10) -> Tuple[Optional[str], Optional[dict]]:
        """
        Listen for user speech and transcribe it
        
        Args:
            timeout: Maximum time to wait for speech
        
        Returns:
            Tuple of (transcribed_text, metadata) or (None, None) if error
        """
        try:
            with sr.Microphone(sample_rate=self.sample_rate) as source:
                print("Listening...")
                
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
                
                # Save to temporary file for Whisper
                temp_path = Path("sounds/temp_recording.wav")
                with open(temp_path, "wb") as f:
                    f.write(audio.get_wav_data())
                
                # Transcribe with Whisper
                result = self.model.transcribe(
                    str(temp_path),
                    language=self.language,
                    fp16=False
                )
                
                transcription = result["text"].strip()
                
                # Extract metadata
                metadata = {
                    'language': result.get('language', 'en'),
                    'timestamp': datetime.now().isoformat(),
                    'audio_path': str(temp_path)
                }
                
                print(f"Transcribed: {transcription}")
                
                # Check for conversation mode triggers
                transcription_lower = transcription.lower()
                if self.conversation_trigger in transcription_lower:
                    self.conversation_mode = True
                    metadata['conversation_mode_activated'] = True
                elif self.exit_phrase in transcription_lower:
                    self.conversation_mode = False
                    metadata['conversation_mode_deactivated'] = True
                
                return transcription, metadata
                
        except sr.WaitTimeoutError:
            print("No speech detected within timeout period")
            return None, None
        except Exception as e:
            print(f"Speech recognition error: {e}")
            return None, None
    
    def is_conversation_mode_active(self) -> bool:
        """Check if conversation mode is currently active"""
        return self.conversation_mode
    
    def activate_conversation_mode(self) -> None:
        """Manually activate conversation mode"""
        self.conversation_mode = True
        print("Conversation mode activated")
    
    def deactivate_conversation_mode(self) -> None:
        """Manually deactivate conversation mode"""
        self.conversation_mode = False
        print("Conversation mode deactivated")
    
    def continuous_listen(self, callback, duration: Optional[float] = None) -> None:
        """
        Continuously listen and call callback function with transcriptions
        Used in conversation mode
        
        Args:
            callback: Function to call with transcribed text
            duration: Maximum duration to listen (None for infinite)
        """
        start_time = datetime.now()
        
        while self.conversation_mode:
            if duration:
                elapsed = (datetime.now() - start_time).total_seconds()
                if elapsed > duration:
                    break
            
            text, metadata = self.listen(timeout=5)
            
            if text:
                callback(text, metadata)
            
            # Check if conversation mode was deactivated
            if metadata and metadata.get('conversation_mode_deactivated'):
                break
