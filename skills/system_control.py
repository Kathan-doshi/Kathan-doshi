"""
System Control Skills for Yui AI Companion

Provides advanced PC control including GUI automation, window management,
system control, and application interaction capabilities.
"""

import asyncio
import logging
import os
import platform
import subprocess
import time
from typing import Dict, List, Optional, Any, Tuple

import pyautogui
import pygetwindow as gw

# Windows-specific imports
if platform.system() == 'Windows':
    import win32api
    import win32con
    import win32gui

class SystemControl:
    """
    System Control skills for PC automation

    Handles window management, application control, system commands,
    and GUI automation tasks.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("System_Control")

        # Control settings
        self.automation_level = config["skills"]["system_control"]["automation_level"]
        self.enabled = config["skills"]["system_control"]["enabled"]

        # Screen dimensions for automation
        self.screen_width, self.screen_height = pyautogui.size()

        # Automation safety settings
        self.max_automation_attempts = 3
        self.automation_timeout = 10.0  # seconds

        # Initialize PyAutoGUI
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        pyautogui.PAUSE = 0.5  # Delay between actions

        # Application shortcuts and common paths
        self.common_apps = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe",
            "word": "WINWORD.EXE",
            "excel": "EXCEL.EXE",
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "vscode": "Code.exe"
        }

    def minimize_window(self, window_title: str = None) -> bool:
        """
        Minimize a window by title

        Args:
            window_title: Title of window to minimize (None for active window)

        Returns:
            True if successful
        """
        try:
            if window_title:
                windows = gw.getWindowsWithTitle(window_title)
                if windows:
                    windows[0].minimize()
                    return True
            else:
                # Minimize active window
                active_window = gw.getActiveWindow()
                if active_window:
                    active_window.minimize()
                    return True

            return False

        except Exception as e:
            self.logger.error(f"Error minimizing window: {e}")
            return False

    def maximize_window(self, window_title: str = None) -> bool:
        """
        Maximize a window by title

        Args:
            window_title: Title of window to maximize (None for active window)

        Returns:
            True if successful
        """
        try:
            if window_title:
                windows = gw.getWindowsWithTitle(window_title)
                if windows:
                    windows[0].maximize()
                    return True
            else:
                # Maximize active window
                active_window = gw.getActiveWindow()
                if active_window:
                    active_window.maximize()
                    return True

            return False

        except Exception as e:
            self.logger.error(f"Error maximizing window: {e}")
            return False

    def close_window(self, window_title: str = None) -> bool:
        """
        Close a window by title

        Args:
            window_title: Title of window to close (None for active window)

        Returns:
            True if successful
        """
        try:
            if window_title:
                windows = gw.getWindowsWithTitle(window_title)
                if windows:
                    windows[0].close()
                    return True
            else:
                # Close active window
                active_window = gw.getActiveWindow()
                if active_window:
                    active_window.close()
                    return True

            return False

        except Exception as e:
            self.logger.error(f"Error closing window: {e}")
            return False

    def switch_to_window(self, window_title: str) -> bool:
        """
        Switch focus to a window by title

        Args:
            window_title: Title of window to switch to

        Returns:
            True if successful
        """
        try:
            windows = gw.getWindowsWithTitle(window_title)
            if windows:
                windows[0].activate()
                return True
            return False

        except Exception as e:
            self.logger.error(f"Error switching to window: {e}")
            return False

    def get_open_windows(self) -> List[str]:
        """
        Get list of currently open window titles

        Returns:
            List of window titles
        """
        try:
            windows = gw.getAllWindows()
            titles = [window.title for window in windows if window.title]
            return titles
        except Exception as e:
            self.logger.error(f"Error getting open windows: {e}")
            return []

    def move_window(self, window_title: str, x: int, y: int, width: int, height: int) -> bool:
        """
        Move and resize a window

        Args:
            window_title: Title of window to move
            x, y: New position coordinates
            width, height: New size

        Returns:
            True if successful
        """
        try:
            windows = gw.getWindowsWithTitle(window_title)
            if windows:
                window = windows[0]
                window.moveTo(x, y)
                window.resizeTo(width, height)
                return True
            return False

        except Exception as e:
            self.logger.error(f"Error moving window: {e}")
            return False

    def set_volume(self, level: int) -> bool:
        """
        Set system volume

        Args:
            level: Volume level (0-100)

        Returns:
            True if successful
        """
        try:
            if platform.system() == 'Windows':
                # Windows volume control
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))

                # Convert 0-100 to 0.0-1.0
                volume_level = min(100, max(0, level)) / 100.0
                volume.SetMasterVolumeLevelScalar(volume_level, None)

            elif platform.system() == 'Darwin':  # macOS
                # macOS volume control via osascript
                subprocess.run(['osascript', '-e', f'set volume output volume {level}'], check=True)

            else:  # Linux
                # Linux volume control via pactl
                subprocess.run(['pactl', 'set-sink-volume', '@DEFAULT_SINK@', f'{level}%'], check=True)

            return True

        except Exception as e:
            self.logger.error(f"Error setting volume: {e}")
            return False

    def mute_volume(self, mute: bool = True) -> bool:
        """
        Mute or unmute system volume

        Args:
            mute: True to mute, False to unmute

        Returns:
            True if successful
        """
        try:
            if platform.system() == 'Windows':
                # Windows mute control
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))

                volume.SetMute(mute, None)

            elif platform.system() == 'Darwin':  # macOS
                state = "true" if mute else "false"
                subprocess.run(['osascript', '-e', f'set volume output muted {state}'], check=True)

            else:  # Linux
                state = "1" if mute else "0"
                subprocess.run(['pactl', 'set-sink-mute', '@DEFAULT_SINK@', state], check=True)

            return True

        except Exception as e:
            self.logger.error(f"Error muting volume: {e}")
            return False

    def launch_application(self, app_name: str) -> bool:
        """
        Launch an application

        Args:
            app_name: Name or path of application to launch

        Returns:
            True if successful
        """
        try:
            if app_name in self.common_apps:
                app_path = self.common_apps[app_name]
            else:
                app_path = app_name

            if platform.system() == 'Windows':
                subprocess.Popen([app_path])
            else:
                subprocess.Popen([app_path])

            self.logger.info(f"Launched application: {app_name}")
            return True

        except Exception as e:
            self.logger.error(f"Error launching application {app_name}: {e}")
            return False

    def click_at_position(self, x: int, y: int, button: str = "left", clicks: int = 1) -> bool:
        """
        Click at specific screen coordinates

        Args:
            x, y: Screen coordinates
            button: Mouse button ("left", "right", "middle")
            clicks: Number of clicks

        Returns:
            True if successful
        """
        try:
            # Validate coordinates
            if not (0 <= x <= self.screen_width and 0 <= y <= self.screen_height):
                self.logger.error(f"Coordinates ({x}, {y}) out of screen bounds")
                return False

            # Map button names to pyautogui constants
            button_map = {
                "left": "left",
                "right": "right",
                "middle": "middle"
            }

            if button not in button_map:
                self.logger.error(f"Invalid button: {button}")
                return False

            # Perform click
            pyautogui.click(x, y, button=button_map[button], clicks=clicks)
            return True

        except Exception as e:
            self.logger.error(f"Error clicking at ({x}, {y}): {e}")
            return False

    def type_text(self, text: str, interval: float = 0.1) -> bool:
        """
        Type text at current cursor position

        Args:
            text: Text to type
            interval: Delay between keystrokes in seconds

        Returns:
            True if successful
        """
        try:
            pyautogui.write(text, interval=interval)
            return True

        except Exception as e:
            self.logger.error(f"Error typing text: {e}")
            return False

    def press_key(self, key: str, modifiers: List[str] = None) -> bool:
        """
        Press a key or key combination

        Args:
            key: Key to press
            modifiers: List of modifier keys (ctrl, alt, shift, win)

        Returns:
            True if successful
        """
        try:
            if modifiers:
                # Press modifiers first
                for modifier in modifiers:
                    pyautogui.keyDown(modifier)

                # Press main key
                pyautogui.press(key)

                # Release modifiers
                for modifier in reversed(modifiers):
                    pyautogui.keyUp(modifier)
            else:
                pyautogui.press(key)

            return True

        except Exception as e:
            self.logger.error(f"Error pressing key {key}: {e}")
            return False

    def scroll(self, x: int, y: int, direction: str = "down", clicks: int = 3) -> bool:
        """
        Scroll at current position

        Args:
            x, y: Scroll position (if needed)
            direction: Scroll direction ("up", "down", "left", "right")
            clicks: Number of scroll clicks

        Returns:
            True if successful
        """
        try:
            if direction == "up":
                pyautogui.scroll(clicks)
            elif direction == "down":
                pyautogui.scroll(-clicks)
            elif direction == "left":
                pyautogui.hscroll(clicks)
            elif direction == "right":
                pyautogui.hscroll(-clicks)
            else:
                self.logger.error(f"Invalid scroll direction: {direction}")
                return False

            return True

        except Exception as e:
            self.logger.error(f"Error scrolling: {e}")
            return False

    def take_screenshot(self, region: Tuple[int, int, int, int] = None) -> Optional[str]:
        """
        Take a screenshot

        Args:
            region: Screenshot region as (x, y, width, height) tuple

        Returns:
            Path to saved screenshot file, or None if failed
        """
        try:
            import tempfile
            import os

            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                screenshot_path = temp_file.name

            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()

            screenshot.save(screenshot_path)
            self.logger.info(f"Screenshot saved to: {screenshot_path}")
            return screenshot_path

        except Exception as e:
            self.logger.error(f"Error taking screenshot: {e}")
            return None

    def find_image_on_screen(self, image_path: str, confidence: float = 0.9) -> Optional[Tuple[int, int]]:
        """
        Find an image on screen and return its position

        Args:
            image_path: Path to image to find
            confidence: Confidence threshold (0-1)

        Returns:
            (x, y) coordinates if found, None otherwise
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image file not found: {image_path}")
                return None

            # Locate image on screen
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=confidence
            )

            if location:
                self.logger.info(f"Found image at: {location}")
                return location
            else:
                return None

        except Exception as e:
            self.logger.error(f"Error finding image on screen: {e}")
            return None

    def click_on_image(self, image_path: str, confidence: float = 0.9) -> bool:
        """
        Find and click on an image on screen

        Args:
            image_path: Path to image to click
            confidence: Confidence threshold

        Returns:
            True if successful
        """
        location = self.find_image_on_screen(image_path, confidence)
        if location:
            x, y = location
            return self.click_at_position(x, y)
        return False

    def system_command(self, command: str) -> Tuple[bool, str]:
        """
        Execute a system command

        Args:
            command: System command to execute

        Returns:
            (success, output) tuple
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.automation_timeout
            )

            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, result.stderr.strip()

        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, str(e)

    def shutdown_system(self, delay_seconds: int = 0) -> bool:
        """
        Shutdown the system

        Args:
            delay_seconds: Delay before shutdown

        Returns:
            True if successful
        """
        try:
            if platform.system() == 'Windows':
                if delay_seconds > 0:
                    subprocess.run(['shutdown', '/s', '/t', str(delay_seconds)], check=True)
                else:
                    subprocess.run(['shutdown', '/s', '/t', '0'], check=True)
            else:
                subprocess.run(['sudo', 'shutdown', '-h', f'+{delay_seconds}'], check=True)

            return True

        except Exception as e:
            self.logger.error(f"Error shutting down system: {e}")
            return False

    def restart_system(self, delay_seconds: int = 0) -> bool:
        """
        Restart the system

        Args:
            delay_seconds: Delay before restart

        Returns:
            True if successful
        """
        try:
            if platform.system() == 'Windows':
                if delay_seconds > 0:
                    subprocess.run(['shutdown', '/r', '/t', str(delay_seconds)], check=True)
                else:
                    subprocess.run(['shutdown', '/r', '/t', '0'], check=True)
            else:
                subprocess.run(['sudo', 'shutdown', '-r', f'+{delay_seconds}'], check=True)

            return True

        except Exception as e:
            self.logger.error(f"Error restarting system: {e}")
            return False

    def lock_screen(self) -> bool:
        """
        Lock the screen

        Returns:
            True if successful
        """
        try:
            if platform.system() == 'Windows':
                # Windows lock screen
                subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'], check=True)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "q" using {control down, command down}'], check=True)
            else:  # Linux
                subprocess.run(['xdg-screensaver', 'lock'], check=True)

            return True

        except Exception as e:
            self.logger.error(f"Error locking screen: {e}")
            return False

    def adjust_brightness(self, level: int) -> bool:
        """
        Adjust screen brightness

        Args:
            level: Brightness level (0-100)

        Returns:
            True if successful
        """
        try:
            if platform.system() == 'Windows':
                # Windows brightness control (requires external tool or WMI)
                # This is a simplified implementation
                self.logger.warning("Brightness control not fully implemented for Windows")
                return False

            elif platform.system() == 'Darwin':  # macOS
                subprocess.run(['osascript', '-e', f'tell application "System Events" to set brightness of display to {level}'], check=True)

            else:  # Linux
                # Linux brightness control (varies by system)
                subprocess.run(['brightnessctl', 'set', f'{level}%'], check=True)

            return True

        except Exception as e:
            self.logger.error(f"Error adjusting brightness: {e}")
            return False

    def get_system_info(self) -> Dict[str, Any]:
        """
        Get comprehensive system information

        Returns:
            Dictionary with system information
        """
        try:
            info = {
                "platform": platform.system(),
                "version": platform.version(),
                "architecture": platform.architecture(),
                "processor": platform.processor(),
                "screen_size": (self.screen_width, self.screen_height),
                "open_windows": len(self.get_open_windows()),
                "current_volume": "unknown",  # Would need additional implementation
                "current_brightness": "unknown"  # Would need additional implementation
            }

            return info

        except Exception as e:
            self.logger.error(f"Error getting system info: {e}")
            return {"error": str(e)}