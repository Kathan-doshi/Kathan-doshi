"""
Text-to-Speech Engine for Yui AI Companion

Handles voice synthesis using Piper TTS for natural, offline speech.
Provides emotional intonation and personality in voice output.
"""

import asyncio
import logging
import os
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Optional, Dict, Any

class TTSEngine:
    """
    Text-to-Speech engine using Piper TTS

    Provides natural voice synthesis with emotional awareness.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("TTS_Engine")

        # TTS configuration
        self.provider = config["audio"]["tts"]["provider"]
        self.voice = config["audio"]["tts"]["voice"]
        self.voice_path = config["audio"]["tts"]["voice_path"]

        # Verify voice file exists
        if not os.path.exists(self.voice_path):
            self.logger.warning(f"Voice file not found: {self.voice_path}")
            self.logger.info("Please download the Piper voice model and place it in assets/voices/")

        # Piper TTS executable path (adjust if needed)
        self.piper_path = "piper"  # Assumes it's in PATH

        # Audio output settings
        self.sample_rate = 22050  # Piper default
        self.channels = 1

        # Emotional intonation settings
        self.emotion_multipliers = {
            "happy": 1.2,
            "excited": 1.3,
            "sad": 0.8,
            "calm": 0.9,
            "angry": 1.1
        }

    def speak(self, text: str, emotion: str = "neutral", speed: float = 1.0) -> bool:
        """
        Convert text to speech and play it

        Args:
            text: Text to synthesize
            emotion: Emotional tone for the speech
            speed: Speech speed multiplier

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create temporary WAV file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_path = temp_file.name

            # Generate speech with Piper
            success = self._synthesize_speech(text, temp_path, emotion, speed)

            if success:
                # Play the audio file
                self._play_audio(temp_path)
                # Clean up temp file
                os.unlink(temp_path)
                return True
            else:
                self.logger.error("Failed to synthesize speech")
                return False

        except Exception as e:
            self.logger.error(f"Error in TTS: {e}")
            return False

    async def speak_async(self, text: str, emotion: str = "neutral", speed: float = 1.0) -> bool:
        """
        Async version of speak for non-blocking operation
        """
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.speak, text, emotion, speed)

    def _synthesize_speech(self, text: str, output_path: str, emotion: str, speed: float) -> bool:
        """
        Synthesize speech using Piper TTS

        Args:
            text: Text to synthesize
            output_path: Path for output WAV file
            emotion: Emotional tone
            speed: Speed multiplier

        Returns:
            True if successful
        """
        try:
            # Adjust speed based on emotion if specified
            if emotion in self.emotion_multipliers:
                speed *= self.emotion_multipliers[emotion]

            # Build Piper command
            cmd = [
                self.piper_path,
                "--model", self.voice_path,
                "--output_file", output_path,
                "--speed", str(speed)
            ]

            # Execute Piper TTS
            result = subprocess.run(
                cmd,
                input=text,
                text=True,
                capture_output=True,
                timeout=30
            )

            if result.returncode == 0:
                self.logger.debug(f"Successfully synthesized: {text[:50]}...")
                return True
            else:
                self.logger.error(f"Piper TTS failed: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error("Piper TTS timed out")
            return False
        except FileNotFoundError:
            self.logger.error("Piper TTS executable not found")
            return False
        except Exception as e:
            self.logger.error(f"Error in speech synthesis: {e}")
            return False

    def _play_audio(self, file_path: str):
        """
        Play audio file using system audio

        Args:
            file_path: Path to WAV file to play
        """
        try:
            # Use playsound for cross-platform audio playback
            from playsound import playsound
            playsound(file_path, block=False)

        except ImportError:
            # Fallback to pygame if playsound not available
            try:
                import pygame
                pygame.mixer.init()
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.play()
                # Wait for playback to finish (simplified)
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)
            except ImportError:
                # Final fallback - use subprocess to play with system audio
                if os.name == 'posix':  # Linux/Mac
                    subprocess.run(['aplay', file_path], check=True)
                elif os.name == 'nt':  # Windows
                    subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{file_path}").PlaySync()'],
                                 check=True)

    def generate_sound_effect(self, effect_type: str, output_path: str) -> bool:
        """
        Generate custom sound effects (chuckles, sighs, etc.)

        Args:
            effect_type: Type of sound effect ('chuckle', 'sigh', 'hmm', etc.)
            output_path: Output file path

        Returns:
            True if successful
        """
        # Sound effect text patterns
        effect_patterns = {
            "chuckle": "Hehe! 😊",
            "sigh": "Ahh... 😔",
            "hmm": "Hmm... 🤔",
            "excited": "Wow! ✨",
            "confused": "Eh? 😕",
            "happy": "Yay! 💖"
        }

        if effect_type not in effect_patterns:
            self.logger.warning(f"Unknown sound effect: {effect_type}")
            return False

        text = effect_patterns[effect_type]
        return self._synthesize_speech(text, output_path, "neutral", 0.8)

    def set_voice(self, voice_name: str):
        """
        Change the active voice

        Args:
            voice_name: Name of the voice to use
        """
        if voice_name != self.voice:
            self.voice = voice_name
            # Update voice path if needed
            self.voice_path = f"assets/voices/{voice_name}.onnx"
            self.logger.info(f"Voice changed to: {voice_name}")

    def get_available_voices(self) -> list:
        """
        Get list of available voice files

        Returns:
            List of available voice names
        """
        voices_dir = Path("assets/voices")
        if not voices_dir.exists():
            return []

        voices = []
        for voice_file in voices_dir.glob("*.onnx"):
            voices.append(voice_file.stem)

        return voices

    def test_voice(self, text: str = "Hello! This is Yui, your cheerful AI companion!"):
        """
        Test the current voice configuration

        Args:
            text: Test text to speak
        """
        self.logger.info("Testing TTS voice...")
        return self.speak(text, emotion="happy")