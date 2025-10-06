from __future__ import annotations
import queue
import threading
import sounddevice as sd
import numpy as np
import whisper
from typing import Callable, Optional
from core.config import AppConfig


class WhisperSTT:
    def __init__(self, config: AppConfig) -> None:
        self.model = whisper.load_model(config.models.stt.model)
        self.running = False
        self.audio_queue: "queue.Queue[np.ndarray]" = queue.Queue()

    def _callback(self, indata, frames, time, status):
        if status:
            pass
        self.audio_queue.put(indata.copy())

    def start_stream(self, on_transcript: Callable[[str], None], device: Optional[int] = None, samplerate: int = 16000) -> None:
        if self.running:
            return
        self.running = True

        def worker():
            with sd.InputStream(channels=1, samplerate=samplerate, callback=self._callback, dtype='float32', device=device):
                buffer = []
                while self.running:
                    try:
                        chunk = self.audio_queue.get(timeout=0.5)
                        buffer.append(chunk)
                        if len(buffer) >= 50:
                            audio = np.concatenate(buffer, axis=0).flatten()
                            result = self.model.transcribe(audio, fp16=False)
                            on_transcript(result.get('text', '').strip())
                            buffer = []
                    except queue.Empty:
                        continue

        threading.Thread(target=worker, daemon=True).start()

    def stop(self) -> None:
        self.running = False
