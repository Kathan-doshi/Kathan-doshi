"""
Proactive Engine for Yui AI Companion
Manages proactive behaviors, rules, and permission-based interactions.
"""

import logging
import threading
import time
import schedule
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
import json

class ProactiveEngine:
    """Manages Yui's proactive behaviors and rule-based interactions"""
    
    def __init__(self, config_manager, personality_core):
        self.config = config_manager
        self.personality = personality_core
        self.logger = logging.getLogger(__name__)
        
        # Proactive settings
        self.enabled = self.config.get('proactive_rules.enabled', True)
        self.rules = self._load_proactive_rules()
        
        # Callbacks for proactive actions
        self.message_callback: Optional[Callable[[str], None]] = None
        self.action_callback: Optional[Callable[[str, Dict], None]] = None
        
        # Activity monitoring
        self.user_activity = {
            'last_interaction': None,
            'work_session_start': None,
            'idle_time': 0,
            'current_application': None,
            'screen_time_today': 0
        }
        
        # Rule execution tracking
        self.rule_execution_history = {}
        self.pending_permissions = []
        
        # Background monitoring thread
        self.monitoring_active = False
        self.monitoring_thread = None
        
        # Scheduler for time-based rules
        self.scheduler_active = False
        self.scheduler_thread = None
        
        if self.enabled:
            self._start_monitoring()
            self._start_scheduler()
    
    def _load_proactive_rules(self) -> List[Dict[str, Any]]:
        """Load proactive rules from configuration"""
        try:
            rules = self.config.get('proactive_rules.rules', [])
            self.logger.info(f"Loaded {len(rules)} proactive rules")
            return rules
        except Exception as e:
            self.logger.error(f"Error loading proactive rules: {e}")
            return []
    
    def set_message_callback(self, callback: Callable[[str], None]) -> None:
        """Set callback for sending proactive messages"""
        self.message_callback = callback
    
    def set_action_callback(self, callback: Callable[[str, Dict], None]) -> None:
        """Set callback for executing proactive actions"""
        self.action_callback = callback
    
    def _start_monitoring(self) -> None:
        """Start background monitoring for activity-based rules"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        self.logger.info("Proactive monitoring started")
    
    def _start_scheduler(self) -> None:
        """Start scheduler for time-based rules"""
        if self.scheduler_active:
            return
        
        self.scheduler_active = True
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        self.logger.info("Proactive scheduler started")
    
    def _monitoring_loop(self) -> None:
        """Main monitoring loop for activity-based rules"""
        while self.monitoring_active:
            try:
                self._update_user_activity()
                self._check_activity_rules()
                time.sleep(30)  # Check every 30 seconds
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(60)
    
    def _scheduler_loop(self) -> None:
        """Main scheduler loop for time-based rules"""
        while self.scheduler_active:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                self.logger.error(f"Error in scheduler loop: {e}")
                time.sleep(60)
    
    def _update_user_activity(self) -> None:
        """Update user activity tracking"""
        try:
            current_time = datetime.now()
            
            # Update idle time
            if self.user_activity['last_interaction']:
                last_interaction = datetime.fromisoformat(self.user_activity['last_interaction'])
                self.user_activity['idle_time'] = (current_time - last_interaction).total_seconds()
            
            # Monitor current application (simplified - would need platform-specific implementation)
            # This is a placeholder for actual application monitoring
            self.user_activity['current_application'] = self._get_current_application()
            
            # Track work session
            if self._is_work_application(self.user_activity['current_application']):
                if not self.user_activity['work_session_start']:
                    self.user_activity['work_session_start'] = current_time.isoformat()
            else:
                self.user_activity['work_session_start'] = None
            
        except Exception as e:
            self.logger.error(f"Error updating user activity: {e}")
    
    def _get_current_application(self) -> Optional[str]:
        """Get currently active application (platform-specific implementation needed)"""
        # Placeholder - would implement platform-specific window detection
        # For now, return None
        return None
    
    def _is_work_application(self, app_name: Optional[str]) -> bool:
        """Check if application is considered work-related"""
        if not app_name:
            return False
        
        work_apps = [
            'code', 'visual studio', 'intellij', 'pycharm', 'sublime',
            'notepad++', 'vim', 'emacs', 'terminal', 'cmd', 'powershell',
            'excel', 'word', 'powerpoint', 'outlook', 'teams', 'slack',
            'zoom', 'webex', 'browser'  # Browser could be work-related
        ]
        
        app_lower = app_name.lower()
        return any(work_app in app_lower for work_app in work_apps)
    
    def _check_activity_rules(self) -> None:
        """Check and execute activity-based proactive rules"""
        try:
            for rule in self.rules:
                if not rule.get('enabled', False) or not rule.get('permission_granted', False):
                    continue
                
                if rule.get('trigger') == 'activity_based':
                    self._evaluate_activity_rule(rule)
                    
        except Exception as e:
            self.logger.error(f"Error checking activity rules: {e}")
    
    def _evaluate_activity_rule(self, rule: Dict[str, Any]) -> None:
        """Evaluate a specific activity-based rule"""
        try:
            rule_id = rule.get('id')
            conditions = rule.get('conditions', {})
            
            # Check if rule was recently executed
            if self._was_recently_executed(rule_id, hours=1):
                return
            
            # Check continuous work time
            if 'continuous_work_time' in conditions:
                required_minutes = conditions['continuous_work_time']
                if self._check_continuous_work_time(required_minutes):
                    self._execute_rule(rule)
            
            # Check idle time
            elif 'idle_time' in conditions:
                required_minutes = conditions['idle_time']
                if self.user_activity['idle_time'] >= (required_minutes * 60):
                    self._execute_rule(rule)
            
            # Check screen time
            elif 'daily_screen_time' in conditions:
                max_hours = conditions['daily_screen_time']
                if self.user_activity['screen_time_today'] >= (max_hours * 3600):
                    self._execute_rule(rule)
                    
        except Exception as e:
            self.logger.error(f"Error evaluating activity rule {rule.get('id')}: {e}")
    
    def _check_continuous_work_time(self, required_minutes: int) -> bool:
        """Check if user has been working continuously for required time"""
        if not self.user_activity['work_session_start']:
            return False
        
        work_start = datetime.fromisoformat(self.user_activity['work_session_start'])
        work_duration = (datetime.now() - work_start).total_seconds() / 60
        
        return work_duration >= required_minutes
    
    def _was_recently_executed(self, rule_id: str, hours: int = 1) -> bool:
        """Check if rule was executed recently"""
        if rule_id not in self.rule_execution_history:
            return False
        
        last_execution = self.rule_execution_history[rule_id]
        last_time = datetime.fromisoformat(last_execution['timestamp'])
        
        return (datetime.now() - last_time).total_seconds() < (hours * 3600)
    
    def _execute_rule(self, rule: Dict[str, Any]) -> None:
        """Execute a proactive rule"""
        try:
            rule_id = rule.get('id')
            rule_name = rule.get('name', 'Unknown Rule')
            
            self.logger.info(f"Executing proactive rule: {rule_name}")
            
            # Generate appropriate message based on rule type
            message = self._generate_rule_message(rule)
            
            if message and self.message_callback:
                self.message_callback(message)
            
            # Execute any associated actions
            if 'action' in rule and self.action_callback:
                self.action_callback(rule['action'], rule.get('action_params', {}))
            
            # Record execution
            self.rule_execution_history[rule_id] = {
                'timestamp': datetime.now().isoformat(),
                'rule_name': rule_name,
                'success': True
            }
            
        except Exception as e:
            self.logger.error(f"Error executing rule {rule.get('id')}: {e}")
    
    def _generate_rule_message(self, rule: Dict[str, Any]) -> Optional[str]:
        """Generate appropriate message for a proactive rule"""
        try:
            rule_id = rule.get('id')
            
            # Generate contextual message based on rule type
            if rule_id == 'morning_greeting':
                return self.personality.generate_proactive_message({
                    'type': 'greeting',
                    'time_context': {'hour': datetime.now().hour}
                })
            
            elif rule_id == 'work_break_reminder':
                messages = [
                    "Hey! You've been working hard for a while. How about taking a little break?",
                    "Time for a quick break! Your brain will thank you for it!",
                    "You've been focused for quite some time. Maybe stretch those legs?",
                    "Break time! Even the most dedicated workers need to recharge!"
                ]
                import random
                return random.choice(messages)
            
            elif rule_id == 'evening_check_in':
                return self.personality.generate_proactive_message({
                    'type': 'check_in',
                    'time_context': {'hour': datetime.now().hour}
                })
            
            elif rule_id == 'encouragement':
                return self.personality.generate_proactive_message({
                    'type': 'encouragement'
                })
            
            # Default message
            return f"Just wanted to check in with you! How are things going?"
            
        except Exception as e:
            self.logger.error(f"Error generating rule message: {e}")
            return None
    
    def add_rule(self, rule: Dict[str, Any]) -> bool:
        """Add a new proactive rule"""
        try:
            # Validate rule structure
            required_fields = ['id', 'name', 'description', 'trigger']
            if not all(field in rule for field in required_fields):
                self.logger.error("Rule missing required fields")
                return False
            
            # Set default values
            rule.setdefault('enabled', False)
            rule.setdefault('permission_granted', False)
            
            # Add to rules list
            self.rules.append(rule)
            
            # Update configuration
            self.config.add_proactive_rule(rule)
            
            # Add to scheduler if time-based
            if rule.get('trigger') == 'time_based':
                self._schedule_time_based_rule(rule)
            
            self.logger.info(f"Added proactive rule: {rule['name']}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding proactive rule: {e}")
            return False
    
    def _schedule_time_based_rule(self, rule: Dict[str, Any]) -> None:
        """Schedule a time-based rule"""
        try:
            conditions = rule.get('conditions', {})
            
            if 'time' in conditions:
                time_str = conditions['time']  # Format: "HH:MM"
                days = conditions.get('days', ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'])
                
                # Schedule for each specified day
                for day in days:
                    if hasattr(schedule.every(), day.lower()):
                        getattr(schedule.every(), day.lower()).at(time_str).do(
                            self._execute_scheduled_rule, rule
                        )
                
                self.logger.info(f"Scheduled rule {rule['name']} for {time_str} on {days}")
                
        except Exception as e:
            self.logger.error(f"Error scheduling time-based rule: {e}")
    
    def _execute_scheduled_rule(self, rule: Dict[str, Any]) -> None:
        """Execute a scheduled time-based rule"""
        if rule.get('enabled', False) and rule.get('permission_granted', False):
            self._execute_rule(rule)
    
    def request_permission(self, rule_id: str, description: str) -> str:
        """Request permission to enable a proactive rule"""
        try:
            # Create permission request
            permission_request = {
                'id': f"perm_{int(time.time())}",
                'rule_id': rule_id,
                'description': description,
                'timestamp': datetime.now().isoformat(),
                'status': 'pending'
            }
            
            self.pending_permissions.append(permission_request)
            
            # Generate permission request message
            address = self.personality.get_appropriate_address('formal')
            message = f"Hi {address}! I'd like to ask your permission for something. {description} Would you like me to do this? You can say 'yes', 'no', or 'ask me later'."
            
            return message
            
        except Exception as e:
            self.logger.error(f"Error requesting permission: {e}")
            return "I'd like to ask for your permission, but I'm having trouble right now."
    
    def handle_permission_response(self, response: str) -> Optional[str]:
        """Handle user's response to permission request"""
        try:
            if not self.pending_permissions:
                return "I don't have any pending permission requests right now."
            
            # Get the most recent permission request
            permission_request = self.pending_permissions[-1]
            rule_id = permission_request['rule_id']
            
            response_lower = response.lower()
            
            if any(word in response_lower for word in ['yes', 'sure', 'okay', 'ok', 'allow', 'grant']):
                # Grant permission
                self._grant_permission(rule_id)
                self.pending_permissions.remove(permission_request)
                return "Great! I've enabled that feature. You can always ask me to disable it later if you change your mind."
            
            elif any(word in response_lower for word in ['no', 'don\'t', 'not', 'deny', 'refuse']):
                # Deny permission
                self.pending_permissions.remove(permission_request)
                return "No problem! I won't enable that feature. You can always ask me about it again later if you change your mind."
            
            elif any(word in response_lower for word in ['later', 'ask', 'remind', 'maybe']):
                # Ask later
                permission_request['status'] = 'ask_later'
                return "Sure! I'll ask you about this again later. No pressure at all!"
            
            else:
                return "I'm not sure if that's a yes or no. Could you please say 'yes', 'no', or 'ask me later'?"
                
        except Exception as e:
            self.logger.error(f"Error handling permission response: {e}")
            return "I'm having trouble processing your response right now."
    
    def _grant_permission(self, rule_id: str) -> None:
        """Grant permission for a proactive rule"""
        try:
            # Update rule in memory
            for rule in self.rules:
                if rule.get('id') == rule_id:
                    rule['permission_granted'] = True
                    rule['enabled'] = True
                    break
            
            # Update configuration
            self.config.update_proactive_rule(rule_id, {
                'permission_granted': True,
                'enabled': True
            })
            
            self.logger.info(f"Granted permission for rule: {rule_id}")
            
        except Exception as e:
            self.logger.error(f"Error granting permission: {e}")
    
    def disable_rule(self, rule_id: str) -> bool:
        """Disable a proactive rule"""
        try:
            # Update rule in memory
            for rule in self.rules:
                if rule.get('id') == rule_id:
                    rule['enabled'] = False
                    break
            
            # Update configuration
            success = self.config.update_proactive_rule(rule_id, {'enabled': False})
            
            if success:
                self.logger.info(f"Disabled proactive rule: {rule_id}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error disabling rule: {e}")
            return False
    
    def enable_rule(self, rule_id: str) -> bool:
        """Enable a proactive rule (if permission already granted)"""
        try:
            rule = next((r for r in self.rules if r.get('id') == rule_id), None)
            if not rule:
                return False
            
            if not rule.get('permission_granted', False):
                self.logger.warning(f"Cannot enable rule {rule_id}: permission not granted")
                return False
            
            # Update rule in memory
            rule['enabled'] = True
            
            # Update configuration
            success = self.config.update_proactive_rule(rule_id, {'enabled': True})
            
            if success:
                self.logger.info(f"Enabled proactive rule: {rule_id}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error enabling rule: {e}")
            return False
    
    def get_rule_status(self) -> Dict[str, Any]:
        """Get status of all proactive rules"""
        try:
            rule_status = {
                'enabled_rules': [],
                'disabled_rules': [],
                'pending_permissions': len(self.pending_permissions),
                'total_rules': len(self.rules)
            }
            
            for rule in self.rules:
                rule_info = {
                    'id': rule.get('id'),
                    'name': rule.get('name'),
                    'description': rule.get('description'),
                    'enabled': rule.get('enabled', False),
                    'permission_granted': rule.get('permission_granted', False)
                }
                
                if rule.get('enabled', False):
                    rule_status['enabled_rules'].append(rule_info)
                else:
                    rule_status['disabled_rules'].append(rule_info)
            
            return rule_status
            
        except Exception as e:
            self.logger.error(f"Error getting rule status: {e}")
            return {}
    
    def update_user_interaction(self, interaction_type: str = 'general') -> None:
        """Update user activity when interaction occurs"""
        self.user_activity['last_interaction'] = datetime.now().isoformat()
        self.user_activity['idle_time'] = 0
        
        # Reset work session if user is actively interacting
        if interaction_type != 'work':
            self.user_activity['work_session_start'] = None
    
    def cleanup(self) -> None:
        """Clean up proactive engine resources"""
        self.monitoring_active = False
        self.scheduler_active = False
        
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=2)
        
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=2)
        
        schedule.clear()
        self.logger.info("Proactive Engine cleaned up")