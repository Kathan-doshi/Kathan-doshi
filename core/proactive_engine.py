"""
Proactive Engine for Yui
Manages permission-based proactive behavior and rules
"""
import json
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import schedule
import threading


class ProactiveRule:
    """Represents a single proactive rule"""
    
    def __init__(
        self,
        rule_id: str,
        name: str,
        description: str,
        trigger_type: str,
        trigger_config: Dict,
        action: str,
        enabled: bool = True
    ):
        self.id = rule_id
        self.name = name
        self.description = description
        self.trigger_type = trigger_type  # 'time', 'event', 'pattern'
        self.trigger_config = trigger_config
        self.action = action
        self.enabled = enabled
        self.created_at = datetime.now().isoformat()
        self.last_triggered = None
    
    def to_dict(self) -> Dict:
        """Convert rule to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'trigger_type': self.trigger_type,
            'trigger_config': self.trigger_config,
            'action': self.action,
            'enabled': self.enabled,
            'created_at': self.created_at,
            'last_triggered': self.last_triggered
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'ProactiveRule':
        """Create rule from dictionary"""
        rule = ProactiveRule(
            rule_id=data['id'],
            name=data['name'],
            description=data['description'],
            trigger_type=data['trigger_type'],
            trigger_config=data['trigger_config'],
            action=data['action'],
            enabled=data.get('enabled', True)
        )
        rule.created_at = data.get('created_at', datetime.now().isoformat())
        rule.last_triggered = data.get('last_triggered')
        return rule


class ProactiveEngine:
    """
    Manages Yui's proactive behaviors with permission-based rule system
    Users can conversationally review, enable, disable, or delete rules
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.rules: List[ProactiveRule] = []
        self.pending_permissions: List[Dict] = []
        self.scheduler_running = False
        
        # Load existing rules
        self._load_rules()
    
    def _load_rules(self) -> None:
        """Load proactive rules from configuration"""
        rules_data = self.config.get_proactive_rules()
        for rule_data in rules_data:
            rule = ProactiveRule.from_dict(rule_data)
            self.rules.append(rule)
    
    def _save_rules(self) -> None:
        """Save all rules to configuration"""
        # Clear existing rules
        self.config.config['proactive_rules']['rules'] = []
        
        # Save all current rules
        for rule in self.rules:
            self.config.add_proactive_rule(rule.to_dict())
    
    def request_permission(
        self,
        rule_name: str,
        description: str,
        trigger_type: str,
        trigger_config: Dict,
        action: str
    ) -> str:
        """
        Request permission to create a new proactive rule
        
        Args:
            rule_name: Human-readable name for the rule
            description: Explanation of what the rule does
            trigger_type: Type of trigger ('time', 'event', 'pattern')
            trigger_config: Configuration for the trigger
            action: Action to perform when triggered
        
        Returns:
            Permission request ID
        """
        import uuid
        request_id = str(uuid.uuid4())[:8]
        
        permission_request = {
            'id': request_id,
            'rule_name': rule_name,
            'description': description,
            'trigger_type': trigger_type,
            'trigger_config': trigger_config,
            'action': action,
            'requested_at': datetime.now().isoformat(),
            'status': 'pending'
        }
        
        self.pending_permissions.append(permission_request)
        
        return request_id
    
    def grant_permission(self, request_id: str) -> bool:
        """
        Grant permission for a pending rule
        
        Args:
            request_id: The permission request ID
        
        Returns:
            True if granted successfully
        """
        for request in self.pending_permissions:
            if request['id'] == request_id and request['status'] == 'pending':
                # Create the rule
                import uuid
                rule = ProactiveRule(
                    rule_id=str(uuid.uuid4())[:8],
                    name=request['rule_name'],
                    description=request['description'],
                    trigger_type=request['trigger_type'],
                    trigger_config=request['trigger_config'],
                    action=request['action'],
                    enabled=True
                )
                
                self.rules.append(rule)
                self._save_rules()
                
                request['status'] = 'granted'
                return True
        
        return False
    
    def deny_permission(self, request_id: str) -> bool:
        """
        Deny permission for a pending rule
        
        Args:
            request_id: The permission request ID
        
        Returns:
            True if denied successfully
        """
        for request in self.pending_permissions:
            if request['id'] == request_id and request['status'] == 'pending':
                request['status'] = 'denied'
                return True
        
        return False
    
    def get_pending_permissions(self) -> List[Dict]:
        """Get all pending permission requests"""
        return [r for r in self.pending_permissions if r['status'] == 'pending']
    
    def list_rules(self, include_disabled: bool = False) -> List[ProactiveRule]:
        """
        List all proactive rules
        
        Args:
            include_disabled: Whether to include disabled rules
        
        Returns:
            List of rules
        """
        if include_disabled:
            return self.rules
        return [r for r in self.rules if r.enabled]
    
    def get_rule(self, rule_id: str) -> Optional[ProactiveRule]:
        """Get a specific rule by ID"""
        for rule in self.rules:
            if rule.id == rule_id:
                return rule
        return None
    
    def enable_rule(self, rule_id: str) -> bool:
        """Enable a disabled rule"""
        rule = self.get_rule(rule_id)
        if rule:
            rule.enabled = True
            self._save_rules()
            return True
        return False
    
    def disable_rule(self, rule_id: str) -> bool:
        """Disable an active rule"""
        rule = self.get_rule(rule_id)
        if rule:
            rule.enabled = False
            self._save_rules()
            return True
        return False
    
    def delete_rule(self, rule_id: str) -> bool:
        """Delete a rule permanently"""
        initial_count = len(self.rules)
        self.rules = [r for r in self.rules if r.id != rule_id]
        
        if len(self.rules) < initial_count:
            self._save_rules()
            return True
        return False
    
    def check_triggers(self, context: Dict[str, Any]) -> List[str]:
        """
        Check if any rules should be triggered based on current context
        
        Args:
            context: Current context (time, events, user state, etc.)
        
        Returns:
            List of actions to perform
        """
        actions = []
        current_time = datetime.now()
        
        for rule in self.rules:
            if not rule.enabled:
                continue
            
            should_trigger = False
            
            # Time-based triggers
            if rule.trigger_type == 'time':
                should_trigger = self._check_time_trigger(rule, current_time)
            
            # Event-based triggers
            elif rule.trigger_type == 'event':
                should_trigger = self._check_event_trigger(rule, context)
            
            # Pattern-based triggers
            elif rule.trigger_type == 'pattern':
                should_trigger = self._check_pattern_trigger(rule, context)
            
            if should_trigger:
                # Check cooldown (don't trigger too frequently)
                if self._check_cooldown(rule, current_time):
                    actions.append(rule.action)
                    rule.last_triggered = current_time.isoformat()
                    self._save_rules()
        
        return actions
    
    def _check_time_trigger(self, rule: ProactiveRule, current_time: datetime) -> bool:
        """Check if a time-based trigger should fire"""
        config = rule.trigger_config
        
        # Daily at specific time
        if config.get('frequency') == 'daily':
            target_time = config.get('time')  # Format: "HH:MM"
            if target_time:
                target_hour, target_minute = map(int, target_time.split(':'))
                if current_time.hour == target_hour and current_time.minute == target_minute:
                    return True
        
        # Interval-based (every N minutes)
        elif config.get('frequency') == 'interval':
            interval_minutes = config.get('interval_minutes', 60)
            if rule.last_triggered:
                last_time = datetime.fromisoformat(rule.last_triggered)
                if (current_time - last_time).total_seconds() >= interval_minutes * 60:
                    return True
            else:
                return True  # First time
        
        return False
    
    def _check_event_trigger(self, rule: ProactiveRule, context: Dict) -> bool:
        """Check if an event-based trigger should fire"""
        config = rule.trigger_config
        event_type = config.get('event_type')
        
        # Check if the event occurred in context
        if 'events' in context:
            for event in context['events']:
                if event.get('type') == event_type:
                    return True
        
        return False
    
    def _check_pattern_trigger(self, rule: ProactiveRule, context: Dict) -> bool:
        """Check if a pattern-based trigger should fire"""
        config = rule.trigger_config
        pattern_type = config.get('pattern_type')
        
        # Work habit monitoring
        if pattern_type == 'work_duration':
            # Check if user has been working for too long
            work_duration = context.get('work_duration_minutes', 0)
            threshold = config.get('threshold_minutes', 60)
            if work_duration >= threshold:
                return True
        
        # Inactivity detection
        elif pattern_type == 'inactivity':
            inactive_duration = context.get('inactive_minutes', 0)
            threshold = config.get('threshold_minutes', 30)
            if inactive_duration >= threshold:
                return True
        
        return False
    
    def _check_cooldown(self, rule: ProactiveRule, current_time: datetime) -> bool:
        """Check if enough time has passed since last trigger (cooldown)"""
        if not rule.last_triggered:
            return True
        
        last_time = datetime.fromisoformat(rule.last_triggered)
        cooldown_minutes = rule.trigger_config.get('cooldown_minutes', 5)
        
        elapsed = (current_time - last_time).total_seconds() / 60
        return elapsed >= cooldown_minutes
    
    def suggest_rule(self, context: Dict[str, Any]) -> Optional[Dict]:
        """
        Suggest a new proactive rule based on observed patterns
        
        Args:
            context: Current context and usage patterns
        
        Returns:
            Suggested rule configuration or None
        """
        # Example: Suggest break reminder if user works long hours
        if context.get('average_work_duration_minutes', 0) > 120:
            return {
                'name': 'Break Reminder',
                'description': 'Remind you to take breaks during long work sessions',
                'trigger_type': 'pattern',
                'trigger_config': {
                    'pattern_type': 'work_duration',
                    'threshold_minutes': 90,
                    'cooldown_minutes': 60
                },
                'action': 'suggest_break'
            }
        
        return None
