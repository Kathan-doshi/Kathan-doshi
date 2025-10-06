from __future__ import annotations
import subprocess
from pathlib import Path
from typing import Optional
from core.config import AppConfig


class PiperTTS:
    def __init__(self, config: AppConfig) -> None:
        self.voice = config.models.tts.voice
        self.sample_rate = config.models.tts.sample_rate
        self.output_dir = Path(config.paths.sounds_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def synthesize(self, text: str, filename: Optional[str] = None) -> Path:
        if not filename:
            safe = "_".join(text[:20].split())
            filename = f"{safe}.wav"
        out = self.output_dir / filename
        # Requires piper binary available in PATH and voice model placed in assets
        cmd = [
            "piper", "--model", str(Path("assets") / f"{self.voice}.onnx"),
            "--output_file", str(out),
        ]
        proc = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True)
        if proc.returncode != 0:
            raise RuntimeError(f"Piper failed: {proc.stderr.decode()}")
        return out
