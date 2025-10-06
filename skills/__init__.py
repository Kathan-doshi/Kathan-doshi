"""
Yui AI Companion - Skills Module
Contains various skill modules for different capabilities.
"""

from .skill_manager import SkillManager
from .system_control import SystemControlSkill
from .media_control import MediaControlSkill
from .web_skills import WebSkill

__all__ = [
    'SkillManager',
    'SystemControlSkill',
    'MediaControlSkill', 
    'WebSkill'
]