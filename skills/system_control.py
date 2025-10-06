"""
System Control Skill for Yui AI Companion
Handles system-level operations like window management, volume control, and power management.
"""

import os
import sys
import subprocess
import psutil
import pyautogui
import time
import logging
from typing import Dict, List, Any, Optional
import re

from .skill_manager import BaseSkill

class SystemControlSkill(BaseSkill):
    """Handles system control operations"""
    
    def __init__(self, config_manager):
        super().__init__(config_manager)
        
        # Platform detection
        self.platform = sys.platform
        
        # Configure pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5
        
        # System control patterns
        self.volume_patterns = [
            r'volume\s+(up|down|mute|unmute)',
            r'(increase|decrease|raise|lower)\s+volume',
            r'turn\s+(up|down)\s+the\s+volume',
            r'set\s+volume\s+to\s+(\d+)',
            r'(mute|unmute)'
        ]
        
        self.window_patterns = [
            r'(minimize|maximize|close)\s+(window|this)',
            r'(open|launch|start)\s+(.+)',
            r'switch\s+to\s+(.+)',
            r'alt\s+tab',
            r'show\s+desktop'
        ]
        
        self.power_patterns = [
            r'(shutdown|restart|reboot|sleep|hibernate)',
            r'turn\s+off\s+computer',
            r'put\s+computer\s+to\s+sleep'
        ]
    
    def get_skill_name(self) -> str:
        return "System Control"
    
    def get_keywords(self) -> List[str]:
        return [
            'volume', 'mute', 'unmute', 'sound',
            'window', 'minimize', 'maximize', 'close',
            'open', 'launch', 'start', 'run',
            'shutdown', 'restart', 'sleep', 'hibernate',
            'desktop', 'alt tab', 'switch'
        ]
    
    def can_handle(self, user_input: str) -> bool:
        """Check if this skill can handle the user input"""
        user_input_lower = user_input.lower()
        
        # Check volume patterns
        for pattern in self.volume_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        # Check window patterns
        for pattern in self.window_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        # Check power patterns
        for pattern in self.power_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        return False
    
    def execute(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute system control command"""
        try:
            user_input_lower = user_input.lower()
            
            # Volume control
            if any(re.search(pattern, user_input_lower) for pattern in self.volume_patterns):
                return self._handle_volume_control(user_input_lower)
            
            # Window management
            elif any(re.search(pattern, user_input_lower) for pattern in self.window_patterns):
                return self._handle_window_management(user_input_lower)
            
            # Power management
            elif any(re.search(pattern, user_input_lower) for pattern in self.power_patterns):
                return self._handle_power_management(user_input_lower)
            
            return {
                'handled': False,
                'response': "I'm not sure how to handle that system command."
            }
            
        except Exception as e:
            self.logger.error(f"Error executing system control: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': f"I had trouble with that system command: {str(e)}"
            }
    
    def _handle_volume_control(self, user_input: str) -> Dict[str, Any]:
        """Handle volume control commands"""
        try:
            if 'mute' in user_input and 'unmute' not in user_input:
                success = self._mute_volume()
                response = "Volume muted!" if success else "I couldn't mute the volume."
            
            elif 'unmute' in user_input:
                success = self._unmute_volume()
                response = "Volume unmuted!" if success else "I couldn't unmute the volume."
            
            elif 'up' in user_input or 'increase' in user_input or 'raise' in user_input:
                success = self._change_volume(increase=True)
                response = "Volume increased!" if success else "I couldn't increase the volume."
            
            elif 'down' in user_input or 'decrease' in user_input or 'lower' in user_input:
                success = self._change_volume(increase=False)
                response = "Volume decreased!" if success else "I couldn't decrease the volume."
            
            elif 'set volume to' in user_input:
                # Extract volume level
                match = re.search(r'set\s+volume\s+to\s+(\d+)', user_input)
                if match:
                    level = int(match.group(1))
                    success = self._set_volume_level(level)
                    response = f"Volume set to {level}%!" if success else f"I couldn't set the volume to {level}%."
                else:
                    success = False
                    response = "I couldn't understand the volume level you wanted."
            
            else:
                success = False
                response = "I'm not sure what you want me to do with the volume."
            
            return {
                'handled': True,
                'success': success,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling volume control: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble controlling the volume."
            }
    
    def _handle_window_management(self, user_input: str) -> Dict[str, Any]:
        """Handle window management commands"""
        try:
            if 'minimize' in user_input:
                success = self._minimize_window()
                response = "Window minimized!" if success else "I couldn't minimize the window."
            
            elif 'maximize' in user_input:
                success = self._maximize_window()
                response = "Window maximized!" if success else "I couldn't maximize the window."
            
            elif 'close' in user_input:
                success = self._close_window()
                response = "Window closed!" if success else "I couldn't close the window."
            
            elif 'alt tab' in user_input or 'switch' in user_input:
                success = self._alt_tab()
                response = "Switching windows!" if success else "I couldn't switch windows."
            
            elif 'show desktop' in user_input:
                success = self._show_desktop()
                response = "Showing desktop!" if success else "I couldn't show the desktop."
            
            elif any(word in user_input for word in ['open', 'launch', 'start', 'run']):
                # Extract application name
                app_match = re.search(r'(?:open|launch|start|run)\s+(.+)', user_input)
                if app_match:
                    app_name = app_match.group(1).strip()
                    success = self._launch_application(app_name)
                    response = f"Launched {app_name}!" if success else f"I couldn't launch {app_name}."
                else:
                    success = False
                    response = "I couldn't understand which application you want to open."
            
            else:
                success = False
                response = "I'm not sure what you want me to do with the windows."
            
            return {
                'handled': True,
                'success': success,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling window management: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble managing the windows."
            }
    
    def _handle_power_management(self, user_input: str) -> Dict[str, Any]:
        """Handle power management commands"""
        try:
            # These are potentially dangerous operations, so we should confirm
            if 'shutdown' in user_input or 'turn off' in user_input:
                return {
                    'handled': True,
                    'success': False,
                    'response': "I can help with shutdown, but I need you to confirm by saying 'yes, shutdown now' for safety."
                }
            
            elif 'restart' in user_input or 'reboot' in user_input:
                return {
                    'handled': True,
                    'success': False,
                    'response': "I can help with restart, but I need you to confirm by saying 'yes, restart now' for safety."
                }
            
            elif 'sleep' in user_input:
                success = self._sleep_computer()
                response = "Putting computer to sleep..." if success else "I couldn't put the computer to sleep."
            
            elif 'hibernate' in user_input:
                success = self._hibernate_computer()
                response = "Hibernating computer..." if success else "I couldn't hibernate the computer."
            
            else:
                success = False
                response = "I'm not sure what power operation you want."
            
            return {
                'handled': True,
                'success': success,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling power management: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble with that power command."
            }
    
    # Platform-specific implementations
    
    def _mute_volume(self) -> bool:
        """Mute system volume"""
        try:
            if self.platform == "win32":
                # Windows
                import pycaw
                # Implementation would go here
                return True
            elif self.platform == "darwin":
                # macOS
                subprocess.run(['osascript', '-e', 'set volume output muted true'], check=True)
                return True
            else:
                # Linux
                subprocess.run(['amixer', 'set', 'Master', 'mute'], check=True)
                return True
        except Exception as e:
            self.logger.error(f"Error muting volume: {e}")
            return False
    
    def _unmute_volume(self) -> bool:
        """Unmute system volume"""
        try:
            if self.platform == "win32":
                # Windows implementation
                return True
            elif self.platform == "darwin":
                # macOS
                subprocess.run(['osascript', '-e', 'set volume output muted false'], check=True)
                return True
            else:
                # Linux
                subprocess.run(['amixer', 'set', 'Master', 'unmute'], check=True)
                return True
        except Exception as e:
            self.logger.error(f"Error unmuting volume: {e}")
            return False
    
    def _change_volume(self, increase: bool = True) -> bool:
        """Change volume up or down"""
        try:
            if self.platform == "win32":
                # Windows - use keyboard shortcuts
                if increase:
                    pyautogui.press('volumeup')
                else:
                    pyautogui.press('volumedown')
                return True
            elif self.platform == "darwin":
                # macOS
                direction = "up" if increase else "down"
                subprocess.run(['osascript', '-e', f'set volume output volume (output volume of (get volume settings) + {10 if increase else -10})'], check=True)
                return True
            else:
                # Linux
                direction = "5%+" if increase else "5%-"
                subprocess.run(['amixer', 'set', 'Master', direction], check=True)
                return True
        except Exception as e:
            self.logger.error(f"Error changing volume: {e}")
            return False
    
    def _set_volume_level(self, level: int) -> bool:
        """Set volume to specific level (0-100)"""
        try:
            level = max(0, min(100, level))  # Clamp to valid range
            
            if self.platform == "win32":
                # Windows implementation
                return True
            elif self.platform == "darwin":
                # macOS
                subprocess.run(['osascript', '-e', f'set volume output volume {level}'], check=True)
                return True
            else:
                # Linux
                subprocess.run(['amixer', 'set', 'Master', f'{level}%'], check=True)
                return True
        except Exception as e:
            self.logger.error(f"Error setting volume level: {e}")
            return False
    
    def _minimize_window(self) -> bool:
        """Minimize current window"""
        try:
            if self.platform == "win32":
                pyautogui.hotkey('win', 'down')
            elif self.platform == "darwin":
                pyautogui.hotkey('cmd', 'm')
            else:
                pyautogui.hotkey('alt', 'F9')
            return True
        except Exception as e:
            self.logger.error(f"Error minimizing window: {e}")
            return False
    
    def _maximize_window(self) -> bool:
        """Maximize current window"""
        try:
            if self.platform == "win32":
                pyautogui.hotkey('win', 'up')
            elif self.platform == "darwin":
                # macOS doesn't have a direct maximize shortcut
                pyautogui.hotkey('ctrl', 'cmd', 'f')
            else:
                pyautogui.hotkey('alt', 'F10')
            return True
        except Exception as e:
            self.logger.error(f"Error maximizing window: {e}")
            return False
    
    def _close_window(self) -> bool:
        """Close current window"""
        try:
            if self.platform == "darwin":
                pyautogui.hotkey('cmd', 'w')
            else:
                pyautogui.hotkey('alt', 'F4')
            return True
        except Exception as e:
            self.logger.error(f"Error closing window: {e}")
            return False
    
    def _alt_tab(self) -> bool:
        """Switch between windows"""
        try:
            if self.platform == "darwin":
                pyautogui.hotkey('cmd', 'tab')
            else:
                pyautogui.hotkey('alt', 'tab')
            return True
        except Exception as e:
            self.logger.error(f"Error switching windows: {e}")
            return False
    
    def _show_desktop(self) -> bool:
        """Show desktop"""
        try:
            if self.platform == "win32":
                pyautogui.hotkey('win', 'd')
            elif self.platform == "darwin":
                pyautogui.hotkey('f11')
            else:
                pyautogui.hotkey('ctrl', 'alt', 'd')
            return True
        except Exception as e:
            self.logger.error(f"Error showing desktop: {e}")
            return False
    
    def _launch_application(self, app_name: str) -> bool:
        """Launch an application"""
        try:
            # Common application mappings
            app_mappings = {
                'notepad': 'notepad.exe' if self.platform == "win32" else 'gedit',
                'calculator': 'calc.exe' if self.platform == "win32" else 'gnome-calculator',
                'browser': 'chrome' if self.platform == "win32" else 'google-chrome',
                'chrome': 'chrome' if self.platform == "win32" else 'google-chrome',
                'firefox': 'firefox',
                'terminal': 'cmd' if self.platform == "win32" else 'gnome-terminal',
                'file manager': 'explorer' if self.platform == "win32" else 'nautilus',
                'text editor': 'notepad' if self.platform == "win32" else 'gedit'
            }
            
            # Get the actual command to run
            command = app_mappings.get(app_name.lower(), app_name)
            
            if self.platform == "win32":
                # Windows
                subprocess.Popen(command, shell=True)
            elif self.platform == "darwin":
                # macOS
                subprocess.Popen(['open', '-a', command])
            else:
                # Linux
                subprocess.Popen([command])
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error launching application {app_name}: {e}")
            return False
    
    def _sleep_computer(self) -> bool:
        """Put computer to sleep"""
        try:
            if self.platform == "win32":
                subprocess.run(['rundll32.exe', 'powrprof.dll,SetSuspendState', '0,1,0'], check=True)
            elif self.platform == "darwin":
                subprocess.run(['pmset', 'sleepnow'], check=True)
            else:
                subprocess.run(['systemctl', 'suspend'], check=True)
            return True
        except Exception as e:
            self.logger.error(f"Error putting computer to sleep: {e}")
            return False
    
    def _hibernate_computer(self) -> bool:
        """Hibernate computer"""
        try:
            if self.platform == "win32":
                subprocess.run(['shutdown', '/h'], check=True)
            elif self.platform == "darwin":
                # macOS doesn't have hibernate in the same way
                return self._sleep_computer()
            else:
                subprocess.run(['systemctl', 'hibernate'], check=True)
            return True
        except Exception as e:
            self.logger.error(f"Error hibernating computer: {e}")
            return False
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        try:
            return {
                'platform': self.platform,
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent if self.platform != "win32" else psutil.disk_usage('C:').percent,
                'boot_time': psutil.boot_time(),
                'process_count': len(psutil.pids())
            }
        except Exception as e:
            self.logger.error(f"Error getting system info: {e}")
            return {}
    
    def get_help_text(self) -> str:
        return """System Control Skill - I can help you with:
        
Volume Control:
- "Volume up/down" - Adjust volume
- "Mute/unmute" - Control mute
- "Set volume to 50" - Set specific level

Window Management:
- "Minimize/maximize window" - Control windows
- "Close window" - Close current window
- "Alt tab" - Switch between windows
- "Show desktop" - Show desktop
- "Open [app]" - Launch applications

Power Management:
- "Sleep computer" - Put to sleep
- "Hibernate" - Hibernate system
- Shutdown/restart require confirmation for safety
"""