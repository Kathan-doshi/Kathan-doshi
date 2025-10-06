"""
Text-to-Speech Engine using Piper TTS
Provides natural, offline female English voice for Yui
"""
import subprocess
import os
from pathlib import Path
from typing import Optional
import wave


class TTSEngine:
    """
    Handles text-to-speech conversion using Piper TTS
    Piper provides high-quality, offline TTS with natural-sounding voices
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.model_path = self.config.get('models.piper.model_path')
        self.voice = self.config.get('models.piper.voice', 'en_US-lessac-medium')
        self.sounds_dir = Path("sounds")
        self.sounds_dir.mkdir(exist_ok=True)
        
        # Pre-generated emotional sounds
        self.emotion_sounds = {
            'chuckle': self.sounds_dir / 'chuckle.wav',
            'sigh': self.sounds_dir / 'sigh.wav',
            'excited': self.sounds_dir / 'excited.wav'
        }
    
    def speak(self, text: str, emotion: Optional[str] = None, speed: float = 1.0) -> bool:
        """
        Convert text to speech and play it
        
        Args:
            text: The text to speak
            emotion: Optional emotion to add before speaking (chuckle, sigh, etc.)
            speed: Speech speed multiplier (default 1.0)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Play emotional sound first if specified
            if emotion and emotion in self.emotion_sounds:
                self._play_emotion_sound(emotion)
            
            # Generate speech with Piper
            output_path = self.sounds_dir / "temp_speech.wav"
            
            # Piper command: echo "text" | piper --model model.onnx --output_file output.wav
            piper_cmd = f'echo "{text}" | piper --model {self.model_path} --output_file {output_path}'
            
            if self._check_piper_installed():
                subprocess.run(piper_cmd, shell=True, check=True)
                
                # Play the generated audio
                self._play_audio(output_path, speed)
                
                return True
            else:
                # Fallback to system TTS if Piper not available
                print(f"[Yui]: {text}")
                return False
                
        except Exception as e:
            print(f"TTS Error: {e}")
            print(f"[Yui]: {text}")  # Fallback to text display
            return False
    
    def _check_piper_installed(self) -> bool:
        """Check if Piper TTS is installed and available"""
        try:
            result = subprocess.run(['which', 'piper'], capture_output=True, text=True)
            return result.returncode == 0
        except Exception:
            return False
    
    def _play_audio(self, audio_path: Path, speed: float = 1.0) -> None:
        """
        Play audio file using aplay (Linux) or fallback to other players
        
        Args:
            audio_path: Path to the audio file
            speed: Playback speed multiplier
        """
        try:
            # Try aplay (Linux)
            if speed != 1.0:
                # Use sox for speed adjustment
                subprocess.run(['play', str(audio_path), 'tempo', str(speed)], check=True)
            else:
                subprocess.run(['aplay', str(audio_path)], check=True)
        except Exception as e:
            print(f"Audio playback error: {e}")
    
    def _play_emotion_sound(self, emotion: str) -> None:
        """Play a pre-generated emotional sound"""
        sound_path = self.emotion_sounds.get(emotion)
        if sound_path and sound_path.exists():
            self._play_audio(sound_path)
    
    def generate_emotion_sounds(self) -> None:
        """
        Generate pre-recorded emotional sounds
        These are short audio clips that add personality to Yui's responses
        """
        emotions = {
            'chuckle': '*giggles softly*',
            'sigh': '*sighs contentedly*',
            'excited': '*excited gasp*'
        }
        
        for emotion, text in emotions.items():
            output_path = self.emotion_sounds[emotion]
            if not output_path.exists():
                try:
                    if self._check_piper_installed():
                        cmd = f'echo "{text}" | piper --model {self.model_path} --output_file {output_path}'
                        subprocess.run(cmd, shell=True, check=True)
                        print(f"Generated {emotion} sound")
                except Exception as e:
                    print(f"Could not generate {emotion} sound: {e}")
    
    def adjust_speaking_style(self, text: str, emotion_state: str) -> str:
        """
        Adjust text based on emotional state to add personality
        This is where Yui's Marin-inspired personality shines through
        
        Args:
            text: Original text
            emotion_state: Current detected emotion (happy, sad, neutral, etc.)
        
        Returns:
            Modified text with personality markers
        """
        if emotion_state == "happy":
            # Add enthusiasm
            if not any(punct in text[-3:] for punct in ['!', '?']):
                text = text.rstrip('.') + "!"
        elif emotion_state == "sad":
            # Add supportive tone
            supportive_phrases = [
                "I'm here for you, master.",
                "You can count on me, Kathan.",
                "Don't worry, we'll figure this out together."
            ]
        
        return text
