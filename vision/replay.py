from __future__ import annotations
from collections import deque
from dataclasses import dataclass
from typing import Deque, Optional
import time
import mss
import numpy as np


@dataclass
class ReplayFrame:
    timestamp: float
    image: np.ndarray


class InstantReplayBuffer:
    def __init__(self, seconds: int = 10, fps: int = 5) -> None:
        self.seconds = seconds
        self.fps = fps
        self.capacity = seconds * fps
        self.buffer: Deque[ReplayFrame] = deque(maxlen=self.capacity)
        self.sct = mss.mss()
        self.monitor = self.sct.monitors[1]

    def capture_once(self) -> None:
        img = np.array(self.sct.grab(self.monitor))[:, :, :3]
        self.buffer.append(ReplayFrame(time.time(), img))

    def last_n_seconds(self, seconds: Optional[int] = None) -> list[ReplayFrame]:
        cutoff = time.time() - float(seconds or self.seconds)
        return [f for f in list(self.buffer) if f.timestamp >= cutoff]
