from __future__ import annotations
import time
import pyautogui

pyautogui.FAILSAFE = True


def click(x: int, y: int) -> None:
    pyautogui.moveTo(x, y, duration=0.1)
    pyautogui.click()


def type_text(text: str) -> None:
    pyautogui.typewrite(text, interval=0.02)


def press(key: str) -> None:
    pyautogui.press(key)


def screenshot(path: str) -> None:
    img = pyautogui.screenshot()
    img.save(path)
