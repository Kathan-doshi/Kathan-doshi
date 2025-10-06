"""
Speech-to-Text Engine for Yui AI Companion

Handles audio recording and transcription using OpenAI Whisper.
Provides high-accuracy speech recognition for voice interactions.
"""

import asyncio
import io
import logging
import os
import tempfile
import threading
import time
import wave
from typing import Optional, Dict, Any, Tuple

import numpy as np
import sounddevice as sd
import soundfile as sf
import whisper

class STTEngine:
    """
    Speech-to-Text engine using OpenAI Whisper

    Records audio input and transcribes it to text with high accuracy.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("STT_Engine")

        # STT configuration
        self.provider = config["audio"]["stt"]["provider"]
        self.model_name = config["audio"]["stt"]["model"]

        # Audio recording settings
        self.sample_rate = 16000  # Whisper prefers 16kHz
        self.channels = 1
        self.dtype = np.int16

        # Recording state
        self.is_recording = False
        self.audio_buffer = []
        self.recording_thread = None

        # Silence detection settings
        self.silence_threshold = 300  # Adjust based on environment
        self.silence_duration = 1.0  # seconds of silence to stop recording
        self.max_recording_duration = 30.0  # maximum recording time

        # Load Whisper model
        self._load_model()

        # Wake word detection (simplified - would use separate model in production)
        self.wake_word_config = config["audio"]["wake_word"]
        self.wake_word_model = None  # Would load actual model here

    def _load_model(self):
        """Load the Whisper model"""
        try:
            self.logger.info(f"Loading Whisper model: {self.model_name}")
            self.model = whisper.load_model(self.model_name)
            self.logger.info("Whisper model loaded successfully")
        except Exception as e:
            self.logger.error(f"Failed to load Whisper model: {e}")
            raise

    def record_audio(self, duration: float = None) -> Optional[np.ndarray]:
        """
        Record audio from microphone

        Args:
            duration: Recording duration in seconds (None for auto-stop on silence)

        Returns:
            Audio data as numpy array, or None if recording failed
        """
        try:
            self.logger.debug("Starting audio recording...")

            if duration:
                # Fixed duration recording
                return self._record_fixed_duration(duration)
            else:
                # Auto-stop recording (silence detection)
                return self._record_with_silence_detection()

        except Exception as e:
            self.logger.error(f"Error recording audio: {e}")
            return None

    async def record_audio_async(self, duration: float = None) -> Optional[np.ndarray]:
        """
        Async version of record_audio
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.record_audio, duration)

    def _record_fixed_duration(self, duration: float) -> Optional[np.ndarray]:
        """Record for a fixed duration"""
        try:
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                blocking=True
            )

            # Normalize audio
            audio_data = self._normalize_audio(audio_data)

            self.logger.debug(f"Recorded {duration}s of audio")
            return audio_data

        except Exception as e:
            self.logger.error(f"Fixed duration recording failed: {e}")
            return None

    def _record_with_silence_detection(self) -> Optional[np.ndarray]:
        """Record until silence is detected"""
        try:
            self.audio_buffer = []
            self.is_recording = True

            # Start recording in a separate thread
            self.recording_thread = threading.Thread(target=self._recording_worker)
            self.recording_thread.start()

            # Monitor for silence or max duration
            start_time = time.time()
            last_sound_time = start_time

            while self.is_recording:
                time.sleep(0.1)

                # Check for max duration
                if time.time() - start_time > self.max_recording_duration:
                    self.logger.debug("Max recording duration reached")
                    break

                # Check for silence (simplified implementation)
                if self.audio_buffer:
                    recent_audio = np.concatenate(self.audio_buffer[-5:])  # Last 0.5s
                    if self._is_silent(recent_audio):
                        if time.time() - last_sound_time > self.silence_duration:
                            self.logger.debug("Silence detected, stopping recording")
                            break
                    else:
                        last_sound_time = time.time()

            # Stop recording
            self.is_recording = False
            if self.recording_thread:
                self.recording_thread.join(timeout=1.0)

            # Combine audio chunks
            if self.audio_buffer:
                audio_data = np.concatenate(self.audio_buffer)
                audio_data = self._normalize_audio(audio_data)

                self.logger.debug(f"Recorded {len(audio_data)/self.sample_rate:.1f}s with silence detection")
                return audio_data
            else:
                self.logger.warning("No audio recorded")
                return None

        except Exception as e:
            self.logger.error(f"Silence detection recording failed: {e}")
            self.is_recording = False
            return None

    def _recording_worker(self):
        """Worker thread for continuous audio recording"""
        try:
            def callback(indata, frames, time_info, status):
                if status:
                    self.logger.warning(f"Recording status: {status}")

                # Add to buffer in chunks of ~0.1s
                self.audio_buffer.append(indata.copy())

                # Keep buffer manageable (last 10 seconds)
                max_chunks = int(10 * self.sample_rate / len(indata))
                if len(self.audio_buffer) > max_chunks:
                    self.audio_buffer = self.audio_buffer[-max_chunks:]

            # Start recording stream
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                callback=callback,
                blocksize=int(0.1 * self.sample_rate)  # 0.1s chunks
            ):
                while self.is_recording:
                    time.sleep(0.1)

        except Exception as e:
            self.logger.error(f"Recording worker error: {e}")
            self.is_recording = False

    def transcribe_audio(self, audio_data: np.ndarray) -> Optional[str]:
        """
        Transcribe audio data to text using Whisper

        Args:
            audio_data: Audio data as numpy array

        Returns:
            Transcribed text, or None if transcription failed
        """
        try:
            # Save audio data to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_path = temp_file.name

                # Write audio data to WAV file
                sf.write(temp_path, audio_data, self.sample_rate)

                # Transcribe with Whisper
                self.logger.debug("Transcribing audio...")
                result = self.model.transcribe(
                    temp_path,
                    language="en",  # Force English for better accuracy
                    task="transcribe",
                    verbose=False
                )

                # Clean up temp file
                os.unlink(temp_path)

                transcription = result["text"].strip()

                if transcription:
                    self.logger.debug(f"Transcription: '{transcription}'")
                    return transcription
                else:
                    self.logger.debug("No speech detected in audio")
                    return None

        except Exception as e:
            self.logger.error(f"Transcription failed: {e}")
            return None

    async def transcribe_audio_async(self, audio_data: np.ndarray) -> Optional[str]:
        """
        Async version of transcribe_audio
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.transcribe_audio, audio_data)

    def _normalize_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """
        Normalize audio data to prevent clipping

        Args:
            audio_data: Raw audio data

        Returns:
            Normalized audio data
        """
        # Convert to float32 for processing
        audio_float = audio_data.astype(np.float32) / np.iinfo(self.dtype).max

        # Simple normalization (could be more sophisticated)
        max_val = np.max(np.abs(audio_float))
        if max_val > 0:
            audio_float = audio_float / max_val

        # Convert back to original dtype
        return (audio_float * np.iinfo(self.dtype).max).astype(self.dtype)

    def _is_silent(self, audio_data: np.ndarray, threshold: int = None) -> bool:
        """
        Check if audio data is below silence threshold

        Args:
            audio_data: Audio data to check
            threshold: Silence threshold (uses default if None)

        Returns:
            True if audio is considered silent
        """
        if threshold is None:
            threshold = self.silence_threshold

        # Calculate RMS (Root Mean Square) of audio
        if len(audio_data) == 0:
            return True

        # Flatten to 1D if multi-channel
        if len(audio_data.shape) > 1:
            audio_data = audio_data.flatten()

        rms = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))

        return rms < threshold

    def detect_wake_word(self, audio_data: np.ndarray) -> bool:
        """
        Detect wake word in audio data (simplified implementation)

        Args:
            audio_data: Audio data to analyze

        Returns:
            True if wake word detected
        """
        # This is a placeholder for actual wake word detection
        # In production, this would use a dedicated wake word model
        try:
            transcription = self.transcribe_audio(audio_data)
            if transcription:
                wake_word = self.config["user"]["preferences"]["wake_word"].lower()
                return wake_word in transcription.lower()
            return False
        except Exception as e:
            self.logger.error(f"Wake word detection failed: {e}")
            return False

    def set_model(self, model_name: str):
        """
        Change the Whisper model being used

        Args:
            model_name: Name of the model to load
        """
        if model_name != self.model_name:
            self.model_name = model_name
            try:
                self._load_model()
                self.logger.info(f"Whisper model changed to: {model_name}")
            except Exception as e:
                self.logger.error(f"Failed to load model {model_name}: {e}")

    def get_available_models(self) -> list:
        """
        Get list of available Whisper models

        Returns:
            List of available model names
        """
        return whisper.available_models()

    def test_recording(self, duration: float = 3.0):
        """
        Test audio recording and transcription

        Args:
            duration: Test recording duration in seconds
        """
        self.logger.info("Testing STT recording and transcription...")
        audio_data = self.record_audio(duration)
        if audio_data is not None:
            transcription = self.transcribe_audio(audio_data)
            if transcription:
                self.logger.info(f"Test successful: '{transcription}'")
                return transcription
            else:
                self.logger.warning("Test recording successful but no transcription")
                return None
        else:
            self.logger.error("Test recording failed")
            return None