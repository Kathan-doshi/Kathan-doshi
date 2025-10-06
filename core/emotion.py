from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from statistics import mean


@dataclass
class EmotionState:
    arousal: float  # 0..1
    valence: float  # -1..1
    label: str      # e.g., 'happy', 'sad'


class EmotionFusion:
    def __init__(self) -> None:
        self.last: Optional[EmotionState] = None

    def fuse(self, vocal: Optional[EmotionState], facial: Optional[EmotionState], text: Optional[EmotionState]) -> EmotionState:
        candidates = [e for e in [vocal, facial, text] if e is not None]
        if not candidates:
            return EmotionState(arousal=0.3, valence=0.0, label="neutral")
        avg_arousal = mean([e.arousal for e in candidates])
        avg_valence = mean([e.valence for e in candidates])
        label = self._label(avg_valence, avg_arousal)
        self.last = EmotionState(avg_arousal, avg_valence, label)
        return self.last

    def _label(self, valence: float, arousal: float) -> str:
        if valence > 0.3 and arousal > 0.5:
            return "excited"
        if valence > 0.2:
            return "happy"
        if valence < -0.3 and arousal > 0.4:
            return "angry"
        if valence < -0.2:
            return "sad"
        return "neutral"
