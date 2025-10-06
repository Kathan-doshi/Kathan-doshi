"""
Configuration Manager for Yui AI Companion
Handles loading, saving, and managing all configuration settings.
"""

import json
import os
from typing import Dict, Any, Optional
import logging

class ConfigManager:
    """Manages configuration settings for Yui"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self.logger = logging.getLogger(__name__)
        self.load_config()
    
    def load_config(self) -> None:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                self.logger.info(f"Configuration loaded from {self.config_path}")
            else:
                self.logger.warning(f"Config file {self.config_path} not found. Please copy from config.template.json")
                # Load template as fallback
                if os.path.exists("config.template.json"):
                    with open("config.template.json", 'r', encoding='utf-8') as f:
                        self.config = json.load(f)
                    self.logger.info("Loaded template configuration as fallback")
                else:
                    raise FileNotFoundError("Neither config.json nor config.template.json found")
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
            raise
    
    def save_config(self) -> None:
        """Save current configuration to file"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Configuration saved to {self.config_path}")
        except Exception as e:
            self.logger.error(f"Error saving configuration: {e}")
            raise
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        Example: get('user.name') -> config['user']['name']
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any) -> None:
        """
        Set configuration value using dot notation
        Example: set('user.name', 'Kathan')
        """
        keys = key_path.split('.')
        config_ref = self.config
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in config_ref:
                config_ref[key] = {}
            config_ref = config_ref[key]
        
        # Set the final value
        config_ref[keys[-1]] = value
        self.save_config()
    
    def add_proactive_rule(self, rule: Dict[str, Any]) -> None:
        """Add a new proactive rule"""
        if 'proactive_rules' not in self.config:
            self.config['proactive_rules'] = {'enabled': True, 'rules': []}
        
        self.config['proactive_rules']['rules'].append(rule)
        self.save_config()
        self.logger.info(f"Added proactive rule: {rule.get('name', 'Unnamed')}")
    
    def update_proactive_rule(self, rule_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing proactive rule"""
        rules = self.get('proactive_rules.rules', [])
        
        for rule in rules:
            if rule.get('id') == rule_id:
                rule.update(updates)
                self.save_config()
                self.logger.info(f"Updated proactive rule: {rule_id}")
                return True
        
        self.logger.warning(f"Proactive rule not found: {rule_id}")
        return False
    
    def remove_proactive_rule(self, rule_id: str) -> bool:
        """Remove a proactive rule"""
        rules = self.get('proactive_rules.rules', [])
        
        for i, rule in enumerate(rules):
            if rule.get('id') == rule_id:
                del rules[i]
                self.save_config()
                self.logger.info(f"Removed proactive rule: {rule_id}")
                return True
        
        self.logger.warning(f"Proactive rule not found: {rule_id}")
        return False
    
    def get_user_name(self) -> str:
        """Get the user's name"""
        return self.get('user.name', 'User')
    
    def get_preferred_address(self) -> list:
        """Get preferred ways to address the user"""
        return self.get('user.preferred_address', ['sir'])
    
    def get_personality_settings(self) -> Dict[str, float]:
        """Get personality configuration"""
        return self.get('personality', {
            'energy_level': 0.8,
            'empathy_sensitivity': 0.7,
            'proactivity_level': 0.6,
            'formality_level': 0.3
        })