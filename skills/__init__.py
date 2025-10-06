"""
Skills modules for Yui AI companion

This package contains specialized skill modules for different capabilities:
- System Control: PC automation and system management
- Media Control: Media playback and management
- Web Skills: Web interaction and data retrieval
"""

from .system_control import SystemControl
from .media_control import MediaControl
from .web_skills import WebSkills

__all__ = [
    'SystemControl',
    'MediaControl',
    'WebSkills'
]