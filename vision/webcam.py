from __future__ import annotations
import cv2
from typing import Callable, Optional


class WebcamManager:
    def __init__(self, index: int = 0) -> None:
        self.index = index
        self.cap: Optional[cv2.VideoCapture] = None

    def start(self) -> None:
        self.cap = cv2.VideoCapture(self.index)

    def read(self):
        if not self.cap:
            return None
        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame

    def stop(self) -> None:
        if self.cap:
            self.cap.release()
            self.cap = None
