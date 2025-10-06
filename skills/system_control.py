"""
System Control Module - The Automator
Provides full control over windows, applications, volumes, and system power
Includes GUI automation capabilities
"""
import subprocess
import pyautogui
import psutil
import os
from typing import List, Optional, Dict, Tuple
import time


class SystemControl:
    """
    Advanced PC control capabilities
    - Window management (minimize, maximize, move between monitors)
    - Application volume control
    - System power states
    - GUI automation for any application
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        
        # PyAutoGUI safety settings
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        pyautogui.PAUSE = 0.5  # Pause between actions
    
    # === Window Management ===
    
    def get_active_window(self) -> Optional[str]:
        """Get the title of the currently active window"""
        try:
            result = subprocess.run(
                ['xdotool', 'getactivewindow', 'getwindowname'],
                capture_output=True,
                text=True
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except Exception as e:
            print(f"Error getting active window: {e}")
            return None
    
    def list_windows(self) -> List[Dict[str, str]]:
        """List all open windows"""
        try:
            result = subprocess.run(
                ['wmctrl', '-l'],
                capture_output=True,
                text=True
            )
            
            windows = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    parts = line.split(None, 3)
                    if len(parts) >= 4:
                        windows.append({
                            'id': parts[0],
                            'desktop': parts[1],
                            'title': parts[3]
                        })
            
            return windows
        except Exception as e:
            print(f"Error listing windows: {e}")
            return []
    
    def minimize_window(self, window_title: str) -> bool:
        """Minimize a window by title"""
        try:
            subprocess.run(['wmctrl', '-r', window_title, '-b', 'add,hidden'], check=True)
            return True
        except Exception as e:
            print(f"Error minimizing window: {e}")
            return False
    
    def maximize_window(self, window_title: str) -> bool:
        """Maximize a window by title"""
        try:
            subprocess.run(['wmctrl', '-r', window_title, '-b', 'add,maximized_vert,maximized_horz'], check=True)
            return True
        except Exception as e:
            print(f"Error maximizing window: {e}")
            return False
    
    def close_window(self, window_title: str) -> bool:
        """Close a window by title"""
        try:
            subprocess.run(['wmctrl', '-c', window_title], check=True)
            return True
        except Exception as e:
            print(f"Error closing window: {e}")
            return False
    
    def move_window(self, window_title: str, x: int, y: int, width: int = None, height: int = None) -> bool:
        """Move and optionally resize a window"""
        try:
            if width and height:
                subprocess.run(
                    ['wmctrl', '-r', window_title, '-e', f'0,{x},{y},{width},{height}'],
                    check=True
                )
            else:
                subprocess.run(
                    ['wmctrl', '-r', window_title, '-e', f'0,{x},{y},-1,-1'],
                    check=True
                )
            return True
        except Exception as e:
            print(f"Error moving window: {e}")
            return False
    
    def move_to_monitor(self, window_title: str, monitor_index: int) -> bool:
        """Move window to specific monitor"""
        try:
            # Get monitor configuration
            result = subprocess.run(['xrandr', '--listmonitors'], capture_output=True, text=True)
            monitors = []
            
            for line in result.stdout.split('\n'):
                if 'x' in line and '+' in line:
                    # Parse monitor geometry: WxH+X+Y
                    parts = line.split()
                    for part in parts:
                        if 'x' in part and '+' in part:
                            size, pos = part.split('+', 1)
                            x, y = pos.split('+')
                            monitors.append({'x': int(x), 'y': int(y)})
                            break
            
            if monitor_index < len(monitors):
                monitor = monitors[monitor_index]
                return self.move_window(window_title, monitor['x'], monitor['y'])
            
            return False
        except Exception as e:
            print(f"Error moving to monitor: {e}")
            return False
    
    # === Application Management ===
    
    def launch_application(self, app_name: str) -> bool:
        """Launch an application"""
        try:
            subprocess.Popen([app_name])
            return True
        except Exception as e:
            print(f"Error launching {app_name}: {e}")
            return False
    
    def is_application_running(self, app_name: str) -> bool:
        """Check if an application is running"""
        for proc in psutil.process_iter(['name']):
            try:
                if app_name.lower() in proc.info['name'].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return False
    
    def kill_application(self, app_name: str) -> bool:
        """Terminate an application"""
        killed = False
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if app_name.lower() in proc.info['name'].lower():
                    proc.kill()
                    killed = True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return killed
    
    # === Volume Control ===
    
    def set_system_volume(self, volume: int) -> bool:
        """Set system volume (0-100)"""
        try:
            volume = max(0, min(100, volume))
            subprocess.run(['pactl', 'set-sink-volume', '@DEFAULT_SINK@', f'{volume}%'], check=True)
            return True
        except Exception as e:
            print(f"Error setting volume: {e}")
            return False
    
    def get_system_volume(self) -> Optional[int]:
        """Get current system volume"""
        try:
            result = subprocess.run(
                ['pactl', 'get-sink-volume', '@DEFAULT_SINK@'],
                capture_output=True,
                text=True
            )
            # Parse output to get volume percentage
            for part in result.stdout.split():
                if '%' in part:
                    return int(part.strip('%'))
            return None
        except Exception as e:
            print(f"Error getting volume: {e}")
            return None
    
    def mute_system(self, mute: bool = True) -> bool:
        """Mute or unmute system audio"""
        try:
            value = '1' if mute else '0'
            subprocess.run(['pactl', 'set-sink-mute', '@DEFAULT_SINK@', value], check=True)
            return True
        except Exception as e:
            print(f"Error setting mute: {e}")
            return False
    
    def set_application_volume(self, app_name: str, volume: int) -> bool:
        """Set volume for specific application (Linux PulseAudio)"""
        try:
            # Get list of sink inputs
            result = subprocess.run(['pactl', 'list', 'sink-inputs'], capture_output=True, text=True)
            
            # Parse to find the application
            lines = result.stdout.split('\n')
            sink_input = None
            
            for i, line in enumerate(lines):
                if 'Sink Input #' in line:
                    sink_input = line.split('#')[1]
                if app_name.lower() in line.lower() and sink_input:
                    # Set volume for this sink input
                    subprocess.run(
                        ['pactl', 'set-sink-input-volume', sink_input, f'{volume}%'],
                        check=True
                    )
                    return True
            
            return False
        except Exception as e:
            print(f"Error setting application volume: {e}")
            return False
    
    # === Power Management ===
    
    def shutdown(self, delay_seconds: int = 60) -> bool:
        """Shutdown the system with optional delay"""
        try:
            subprocess.run(['shutdown', '-h', f'+{delay_seconds//60}'], check=True)
            return True
        except Exception as e:
            print(f"Error initiating shutdown: {e}")
            return False
    
    def restart(self, delay_seconds: int = 60) -> bool:
        """Restart the system with optional delay"""
        try:
            subprocess.run(['shutdown', '-r', f'+{delay_seconds//60}'], check=True)
            return True
        except Exception as e:
            print(f"Error initiating restart: {e}")
            return False
    
    def sleep(self) -> bool:
        """Put system to sleep"""
        try:
            subprocess.run(['systemctl', 'suspend'], check=True)
            return True
        except Exception as e:
            print(f"Error putting system to sleep: {e}")
            return False
    
    # === GUI Automation ===
    
    def click_at(self, x: int, y: int, clicks: int = 1, button: str = 'left') -> bool:
        """Click at specific coordinates"""
        try:
            pyautogui.click(x, y, clicks=clicks, button=button)
            return True
        except Exception as e:
            print(f"Error clicking: {e}")
            return False
    
    def type_text(self, text: str, interval: float = 0.05) -> bool:
        """Type text with optional interval between keystrokes"""
        try:
            pyautogui.write(text, interval=interval)
            return True
        except Exception as e:
            print(f"Error typing text: {e}")
            return False
    
    def press_key(self, key: str, presses: int = 1) -> bool:
        """Press a key one or more times"""
        try:
            pyautogui.press(key, presses=presses)
            return True
        except Exception as e:
            print(f"Error pressing key: {e}")
            return False
    
    def hotkey(self, *keys) -> bool:
        """Press a combination of keys (e.g., ctrl, c for copy)"""
        try:
            pyautogui.hotkey(*keys)
            return True
        except Exception as e:
            print(f"Error pressing hotkey: {e}")
            return False
    
    def locate_on_screen(self, image_path: str, confidence: float = 0.9) -> Optional[Tuple[int, int]]:
        """Locate an image on screen and return its center coordinates"""
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                return pyautogui.center(location)
            return None
        except Exception as e:
            print(f"Error locating image: {e}")
            return None
    
    def click_image(self, image_path: str, confidence: float = 0.9) -> bool:
        """Find and click on an image"""
        location = self.locate_on_screen(image_path, confidence)
        if location:
            return self.click_at(location[0], location[1])
        return False
    
    def drag_to(self, x: int, y: int, duration: float = 0.5) -> bool:
        """Drag mouse to coordinates"""
        try:
            pyautogui.dragTo(x, y, duration=duration)
            return True
        except Exception as e:
            print(f"Error dragging: {e}")
            return False
    
    def screenshot(self, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[str]:
        """Take a screenshot and save it"""
        try:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            
            screenshot.save(filename)
            return filename
        except Exception as e:
            print(f"Error taking screenshot: {e}")
            return None
    
    # === Advanced Automation ===
    
    def install_software(self, package_name: str) -> bool:
        """
        Autonomous software installation using GUI automation
        This is a template - customize per package manager
        """
        # Example for APT-based systems
        try:
            # Open terminal
            self.hotkey('ctrl', 'alt', 't')
            time.sleep(1)
            
            # Type install command
            self.type_text(f'sudo apt install -y {package_name}')
            self.press_key('enter')
            
            return True
        except Exception as e:
            print(f"Error installing software: {e}")
            return False
    
    def fill_form(self, form_data: Dict[str, str]) -> bool:
        """
        Fill out a form using tab navigation
        form_data: dict of field values in order
        """
        try:
            for value in form_data.values():
                self.type_text(value)
                self.press_key('tab')
                time.sleep(0.3)
            
            return True
        except Exception as e:
            print(f"Error filling form: {e}")
            return False
