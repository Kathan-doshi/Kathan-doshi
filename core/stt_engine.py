"""
Speech-to-Text Engine for Yui AI Companion
Handles speech recognition using OpenAI's Whisper for high-accuracy transcription.
"""

import whisper
import pyaudio
import wave
import tempfile
import os
import threading
import queue
import logging
import numpy as np
from typing import Optional, Callable, Dict, Any
import time

class STTEngine:
    """Manages speech-to-text recognition using Whisper"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # STT configuration
        self.model_size = self.config.get('models.stt.model_size', 'base')
        self.language = self.config.get('models.stt.language', 'en')
        
        # Audio configuration
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.channels = 1
        self.format = pyaudio.paInt16
        
        # Wake word detection
        self.wake_words = self.config.get('wake_words.standard', ['yui', 'hey yui'])
        self.conversation_triggers = self.config.get('wake_words.conversational_mode', ['let\'s chat'])
        self.stop_triggers = self.config.get('wake_words.stop_conversation', ['that\'s all', 'goodbye yui'])
        
        # Audio processing
        self.audio = None
        self.is_listening = False
        self.is_recording = False
        self.audio_queue = queue.Queue()
        
        # Callbacks
        self.wake_word_callback: Optional[Callable] = None
        self.speech_callback: Optional[Callable] = None
        self.conversation_mode_callback: Optional[Callable] = None
        
        # Voice Activity Detection
        self.vad_threshold = 0.01
        self.silence_duration = 2.0  # seconds of silence before stopping recording
        
        self._load_whisper_model()
        self._initialize_audio()
    
    def _load_whisper_model(self) -> None:
        """Load the Whisper model"""
        try:
            self.logger.info(f"Loading Whisper model: {self.model_size}")
            self.whisper_model = whisper.load_model(self.model_size)
            self.logger.info("Whisper model loaded successfully")
        except Exception as e:
            self.logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def _initialize_audio(self) -> None:
        """Initialize PyAudio for microphone input"""
        try:
            self.audio = pyaudio.PyAudio()
            
            # Get default microphone or use configured device
            device_index = self.config.get('system.microphone_device')
            if device_index is None:
                device_index = self.audio.get_default_input_device_info()['index']
            
            self.microphone_index = device_index
            self.logger.info(f"Using microphone device: {device_index}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize audio: {e}")
            raise
    
    def set_wake_word_callback(self, callback: Callable[[str], None]) -> None:
        """Set callback for wake word detection"""
        self.wake_word_callback = callback
    
    def set_speech_callback(self, callback: Callable[[str], None]) -> None:
        """Set callback for speech recognition results"""
        self.speech_callback = callback
    
    def set_conversation_mode_callback(self, callback: Callable[[bool], None]) -> None:
        """Set callback for conversation mode changes"""
        self.conversation_mode_callback = callback
    
    def start_listening(self) -> None:
        """Start continuous listening for wake words and speech"""
        if self.is_listening:
            return
        
        self.is_listening = True
        self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listen_thread.start()
        self.logger.info("Started listening for wake words and speech")
    
    def stop_listening(self) -> None:
        """Stop listening"""
        self.is_listening = False
        if hasattr(self, 'listen_thread'):
            self.listen_thread.join(timeout=2)
        self.logger.info("Stopped listening")
    
    def _listen_loop(self) -> None:
        """Main listening loop"""
        try:
            stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.microphone_index,
                frames_per_buffer=self.chunk_size
            )
            
            self.logger.info("Audio stream opened, listening...")
            
            audio_buffer = []
            silence_start = None
            
            while self.is_listening:
                try:
                    # Read audio chunk
                    data = stream.read(self.chunk_size, exception_on_overflow=False)
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    
                    # Voice Activity Detection
                    volume = np.sqrt(np.mean(audio_data**2))
                    
                    if volume > self.vad_threshold:
                        # Voice detected
                        audio_buffer.extend(audio_data)
                        silence_start = None
                        
                        if not self.is_recording:
                            self.is_recording = True
                            self.logger.debug("Started recording speech")
                    
                    else:
                        # Silence detected
                        if self.is_recording:
                            if silence_start is None:
                                silence_start = time.time()
                            elif time.time() - silence_start > self.silence_duration:
                                # End of speech detected
                                self.is_recording = False
                                
                                if len(audio_buffer) > self.sample_rate:  # At least 1 second
                                    self._process_audio_buffer(audio_buffer)
                                
                                audio_buffer = []
                                silence_start = None
                                self.logger.debug("Finished recording speech")
                
                except Exception as e:
                    self.logger.error(f"Error in listen loop: {e}")
                    time.sleep(0.1)
            
            stream.stop_stream()
            stream.close()
            
        except Exception as e:
            self.logger.error(f"Error in listening loop: {e}")
    
    def _process_audio_buffer(self, audio_buffer: list) -> None:
        """Process recorded audio buffer"""
        try:
            # Convert to numpy array and save as temporary WAV file
            audio_array = np.array(audio_buffer, dtype=np.int16)
            
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
            
            # Save audio to temporary file
            with wave.open(temp_path, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(self.audio.get_sample_size(self.format))
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_array.tobytes())
            
            # Transcribe with Whisper
            transcription = self._transcribe_audio(temp_path)
            
            # Clean up temporary file
            os.unlink(temp_path)
            
            if transcription:
                self._handle_transcription(transcription)
                
        except Exception as e:
            self.logger.error(f"Error processing audio buffer: {e}")
    
    def _transcribe_audio(self, audio_path: str) -> Optional[str]:
        """Transcribe audio file using Whisper"""
        try:
            result = self.whisper_model.transcribe(
                audio_path,
                language=self.language if self.language != 'auto' else None,
                task='transcribe'
            )
            
            text = result['text'].strip()
            confidence = result.get('confidence', 1.0)
            
            if text and len(text) > 2:  # Filter out very short transcriptions
                self.logger.debug(f"Transcribed: '{text}' (confidence: {confidence:.2f})")
                return text
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error transcribing audio: {e}")
            return None
    
    def _handle_transcription(self, text: str) -> None:
        """Handle transcribed text and check for wake words/commands"""
        text_lower = text.lower()
        
        # Check for conversation mode triggers
        for trigger in self.conversation_triggers:
            if trigger.lower() in text_lower:
                self.logger.info(f"Conversation mode triggered: {text}")
                if self.conversation_mode_callback:
                    self.conversation_mode_callback(True)
                return
        
        # Check for stop conversation triggers
        for trigger in self.stop_triggers:
            if trigger.lower() in text_lower:
                self.logger.info(f"Stop conversation triggered: {text}")
                if self.conversation_mode_callback:
                    self.conversation_mode_callback(False)
                return
        
        # Check for wake words
        wake_word_detected = False
        for wake_word in self.wake_words:
            if wake_word.lower() in text_lower:
                wake_word_detected = True
                self.logger.info(f"Wake word detected: {wake_word}")
                if self.wake_word_callback:
                    self.wake_word_callback(wake_word)
                break
        
        # If wake word detected, extract the command after it
        if wake_word_detected:
            command = self._extract_command_after_wake_word(text)
            if command and self.speech_callback:
                self.speech_callback(command)
        else:
            # In conversation mode, all speech is processed
            if self.speech_callback:
                self.speech_callback(text)
    
    def _extract_command_after_wake_word(self, text: str) -> Optional[str]:
        """Extract command text after wake word"""
        text_lower = text.lower()
        
        for wake_word in self.wake_words:
            wake_word_lower = wake_word.lower()
            if wake_word_lower in text_lower:
                # Find the position after the wake word
                wake_word_pos = text_lower.find(wake_word_lower)
                command_start = wake_word_pos + len(wake_word_lower)
                
                # Extract command text
                command = text[command_start:].strip()
                
                # Remove common filler words at the beginning
                filler_words = ['please', 'can you', 'could you', 'would you']
                command_lower = command.lower()
                
                for filler in filler_words:
                    if command_lower.startswith(filler):
                        command = command[len(filler):].strip()
                        break
                
                return command if len(command) > 2 else None
        
        return None
    
    def transcribe_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Transcribe an audio file and return detailed results"""
        try:
            result = self.whisper_model.transcribe(
                file_path,
                language=self.language if self.language != 'auto' else None,
                task='transcribe',
                verbose=False
            )
            
            return {
                'text': result['text'].strip(),
                'language': result.get('language', 'unknown'),
                'segments': result.get('segments', []),
                'confidence': result.get('confidence', 1.0)
            }
            
        except Exception as e:
            self.logger.error(f"Error transcribing file {file_path}: {e}")
            return None
    
    def set_wake_words(self, wake_words: list) -> None:
        """Update wake words"""
        self.wake_words = wake_words
        self.config.set('wake_words.standard', wake_words)
        self.logger.info(f"Updated wake words: {wake_words}")
    
    def add_wake_word(self, wake_word: str) -> None:
        """Add a new wake word"""
        if wake_word.lower() not in [w.lower() for w in self.wake_words]:
            self.wake_words.append(wake_word)
            self.config.set('wake_words.standard', self.wake_words)
            self.logger.info(f"Added wake word: {wake_word}")
    
    def remove_wake_word(self, wake_word: str) -> None:
        """Remove a wake word"""
        self.wake_words = [w for w in self.wake_words if w.lower() != wake_word.lower()]
        self.config.set('wake_words.standard', self.wake_words)
        self.logger.info(f"Removed wake word: {wake_word}")
    
    def get_audio_devices(self) -> Dict[str, list]:
        """Get available audio input devices"""
        devices = {'input': [], 'output': []}
        
        try:
            for i in range(self.audio.get_device_count()):
                device_info = self.audio.get_device_info_by_index(i)
                
                if device_info['maxInputChannels'] > 0:
                    devices['input'].append({
                        'index': i,
                        'name': device_info['name'],
                        'channels': device_info['maxInputChannels']
                    })
                
                if device_info['maxOutputChannels'] > 0:
                    devices['output'].append({
                        'index': i,
                        'name': device_info['name'],
                        'channels': device_info['maxOutputChannels']
                    })
        
        except Exception as e:
            self.logger.error(f"Error getting audio devices: {e}")
        
        return devices
    
    def test_microphone(self) -> bool:
        """Test if microphone is working"""
        try:
            stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.microphone_index,
                frames_per_buffer=self.chunk_size
            )
            
            # Record for 1 second
            frames = []
            for _ in range(0, int(self.sample_rate / self.chunk_size)):
                data = stream.read(self.chunk_size)
                frames.append(data)
            
            stream.stop_stream()
            stream.close()
            
            # Check if we got audio data
            audio_data = b''.join(frames)
            return len(audio_data) > 0
            
        except Exception as e:
            self.logger.error(f"Microphone test failed: {e}")
            return False
    
    def cleanup(self) -> None:
        """Clean up resources"""
        self.stop_listening()
        if self.audio:
            self.audio.terminate()
        self.logger.info("STT Engine cleaned up")