"""
Skill Manager for Yui AI Companion
Manages and coordinates different skill modules.
"""

import logging
import re
from typing import Dict, List, Optional, Any, Type
from abc import ABC, abstractmethod

# Import skill modules
from .system_control import SystemControlSkill
from .media_control import MediaControlSkill
from .web_skills import WebSkill

class BaseSkill(ABC):
    """Base class for all skills"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    def get_skill_name(self) -> str:
        """Return the name of this skill"""
        pass
    
    @abstractmethod
    def get_keywords(self) -> List[str]:
        """Return keywords that trigger this skill"""
        pass
    
    @abstractmethod
    def can_handle(self, user_input: str) -> bool:
        """Check if this skill can handle the user input"""
        pass
    
    @abstractmethod
    def execute(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the skill and return response"""
        pass
    
    def get_help_text(self) -> str:
        """Return help text for this skill"""
        return f"Help for {self.get_skill_name()} skill"

class SkillManager:
    """Manages all of Yui's skills and capabilities"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # Registered skills
        self.skills: List[BaseSkill] = []
        
        # Skill execution statistics
        self.skill_stats = {}
        
        # Initialize all skills
        self._initialize_skills()
    
    def _initialize_skills(self) -> None:
        """Initialize all available skills"""
        try:
            # List of skill classes to initialize
            skill_classes = [
                SystemControlSkill,
                MediaControlSkill,
                WebSkill
            ]
            
            for skill_class in skill_classes:
                try:
                    skill = skill_class(self.config)
                    self.register_skill(skill)
                    self.logger.info(f"Initialized skill: {skill.get_skill_name()}")
                except Exception as e:
                    self.logger.error(f"Failed to initialize skill {skill_class.__name__}: {e}")
            
            self.logger.info(f"Successfully initialized {len(self.skills)} skills")
            
        except Exception as e:
            self.logger.error(f"Error initializing skills: {e}")
    
    def register_skill(self, skill: BaseSkill) -> None:
        """Register a new skill"""
        try:
            self.skills.append(skill)
            skill_name = skill.get_skill_name()
            self.skill_stats[skill_name] = {
                'executions': 0,
                'successes': 0,
                'failures': 0
            }
            self.logger.info(f"Registered skill: {skill_name}")
        except Exception as e:
            self.logger.error(f"Error registering skill: {e}")
    
    def process_request(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a user request through available skills
        
        Args:
            user_input: The user's input text
            context: Additional context for skill execution
            
        Returns:
            Dictionary with response and execution status
        """
        try:
            if context is None:
                context = {}
            
            # Find the best skill to handle this request
            best_skill = self._find_best_skill(user_input)
            
            if best_skill:
                skill_name = best_skill.get_skill_name()
                self.logger.info(f"Executing skill: {skill_name}")
                
                # Update statistics
                self.skill_stats[skill_name]['executions'] += 1
                
                try:
                    # Execute the skill
                    result = best_skill.execute(user_input, context)
                    
                    # Update success statistics
                    self.skill_stats[skill_name]['successes'] += 1
                    
                    # Ensure result has required fields
                    if not isinstance(result, dict):
                        result = {'response': str(result), 'handled': True}
                    
                    result.setdefault('handled', True)
                    result.setdefault('skill_name', skill_name)
                    
                    return result
                    
                except Exception as e:
                    self.logger.error(f"Error executing skill {skill_name}: {e}")
                    self.skill_stats[skill_name]['failures'] += 1
                    
                    return {
                        'handled': False,
                        'error': str(e),
                        'response': f"I had trouble with that request. {str(e)}"
                    }
            
            # No skill could handle the request
            return {
                'handled': False,
                'response': None
            }
            
        except Exception as e:
            self.logger.error(f"Error processing request: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I'm having trouble processing that request right now."
            }
    
    def _find_best_skill(self, user_input: str) -> Optional[BaseSkill]:
        """Find the best skill to handle the user input"""
        try:
            # First pass: exact keyword matches
            for skill in self.skills:
                if skill.can_handle(user_input):
                    return skill
            
            # Second pass: keyword scoring
            best_skill = None
            best_score = 0
            
            user_input_lower = user_input.lower()
            
            for skill in self.skills:
                score = 0
                keywords = skill.get_keywords()
                
                for keyword in keywords:
                    if keyword.lower() in user_input_lower:
                        # Give higher score for exact matches
                        if keyword.lower() == user_input_lower.strip():
                            score += 10
                        # Medium score for word boundaries
                        elif re.search(r'\b' + re.escape(keyword.lower()) + r'\b', user_input_lower):
                            score += 5
                        # Lower score for partial matches
                        else:
                            score += 1
                
                if score > best_score:
                    best_score = score
                    best_skill = skill
            
            # Only return skill if score is above threshold
            return best_skill if best_score >= 2 else None
            
        except Exception as e:
            self.logger.error(f"Error finding best skill: {e}")
            return None
    
    def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific action (used by proactive engine)"""
        try:
            # Find skill that can handle this action
            for skill in self.skills:
                if hasattr(skill, 'can_handle_action') and skill.can_handle_action(action):
                    return skill.execute_action(action, params)
            
            self.logger.warning(f"No skill found to handle action: {action}")
            return {'success': False, 'error': f'No handler for action: {action}'}
            
        except Exception as e:
            self.logger.error(f"Error executing action {action}: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_available_skills(self) -> List[Dict[str, Any]]:
        """Get information about all available skills"""
        skills_info = []
        
        for skill in self.skills:
            try:
                skill_name = skill.get_skill_name()
                stats = self.skill_stats.get(skill_name, {})
                
                skills_info.append({
                    'name': skill_name,
                    'keywords': skill.get_keywords(),
                    'help_text': skill.get_help_text(),
                    'statistics': stats
                })
            except Exception as e:
                self.logger.error(f"Error getting info for skill: {e}")
        
        return skills_info
    
    def get_skill_by_name(self, name: str) -> Optional[BaseSkill]:
        """Get a skill by its name"""
        for skill in self.skills:
            if skill.get_skill_name().lower() == name.lower():
                return skill
        return None
    
    def get_skill_statistics(self) -> Dict[str, Any]:
        """Get statistics about skill usage"""
        total_executions = sum(stats['executions'] for stats in self.skill_stats.values())
        total_successes = sum(stats['successes'] for stats in self.skill_stats.values())
        total_failures = sum(stats['failures'] for stats in self.skill_stats.values())
        
        success_rate = (total_successes / total_executions * 100) if total_executions > 0 else 0
        
        return {
            'total_skills': len(self.skills),
            'total_executions': total_executions,
            'total_successes': total_successes,
            'total_failures': total_failures,
            'success_rate': success_rate,
            'skill_details': self.skill_stats.copy()
        }
    
    def reload_skills(self) -> bool:
        """Reload all skills (useful for development)"""
        try:
            # Clear existing skills
            self.skills.clear()
            self.skill_stats.clear()
            
            # Reinitialize
            self._initialize_skills()
            
            self.logger.info("Skills reloaded successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error reloading skills: {e}")
            return False
    
    def test_skill(self, skill_name: str, test_input: str) -> Dict[str, Any]:
        """Test a specific skill with input"""
        try:
            skill = self.get_skill_by_name(skill_name)
            if not skill:
                return {'success': False, 'error': f'Skill not found: {skill_name}'}
            
            can_handle = skill.can_handle(test_input)
            
            result = {
                'skill_name': skill_name,
                'test_input': test_input,
                'can_handle': can_handle,
                'keywords': skill.get_keywords()
            }
            
            if can_handle:
                execution_result = skill.execute(test_input, {})
                result['execution_result'] = execution_result
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error testing skill {skill_name}: {e}")
            return {'success': False, 'error': str(e)}