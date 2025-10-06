"""
Configuration Manager for Yui
Handles loading, saving, and accessing configuration data
"""
import json
import os
from typing import Any, Dict, Optional
from pathlib import Path


class ConfigManager:
    """Manages application configuration with safe loading and saving"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self.load_config()
    
    def load_config(self) -> None:
        """Load configuration from JSON file"""
        if not self.config_path.exists():
            print(f"Config file not found at {self.config_path}")
            print("Please copy config.template.json to config.json and fill in your settings")
            # Load template as fallback
            template_path = Path("config.template.json")
            if template_path.exists():
                with open(template_path, 'r') as f:
                    self.config = json.load(f)
            else:
                self.config = self._get_default_config()
        else:
            with open(self.config_path, 'r') as f:
                self.config = json.load(f)
    
    def save_config(self) -> None:
        """Save current configuration to JSON file"""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        Example: get('models.ollama.model') returns 'llama3'
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path: str, value: Any) -> None:
        """
        Set configuration value using dot notation
        Example: set('user.name', 'Kathan')
        """
        keys = key_path.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # Set the value
        config[keys[-1]] = value
        self.save_config()
    
    def add_proactive_rule(self, rule: Dict[str, Any]) -> None:
        """Add a new proactive rule"""
        if 'proactive_rules' not in self.config:
            self.config['proactive_rules'] = {'enabled': True, 'rules': []}
        
        self.config['proactive_rules']['rules'].append(rule)
        self.save_config()
    
    def remove_proactive_rule(self, rule_id: str) -> bool:
        """Remove a proactive rule by ID"""
        if 'proactive_rules' not in self.config:
            return False
        
        rules = self.config['proactive_rules']['rules']
        initial_len = len(rules)
        self.config['proactive_rules']['rules'] = [r for r in rules if r.get('id') != rule_id]
        
        if len(self.config['proactive_rules']['rules']) < initial_len:
            self.save_config()
            return True
        return False
    
    def get_proactive_rules(self) -> list:
        """Get all active proactive rules"""
        return self.get('proactive_rules.rules', [])
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            "user": {"name": "User", "location": "Unknown"},
            "api_keys": {},
            "models": {},
            "audio": {},
            "proactive_rules": {"enabled": True, "rules": []},
            "memory": {
                "journal_path": "data/memory/journal.json",
                "facts_path": "data/memory/facts.json"
            }
        }
