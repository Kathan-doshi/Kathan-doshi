"""
Proactive Engine for Yui AI Companion

Manages Yui's proactive behaviors, rules, and initiative.
Handles permission-based monitoring and user preference management.
"""

import asyncio
import json
import logging
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable

class ProactiveEngine:
    """
    Proactive Engine for managing Yui's initiative and rules

    Handles permission-based monitoring, scheduled actions, and user preferences.
    """

    def __init__(self, config: Dict[str, Any], yui_instance):
        self.config = config
        self.yui = yui_instance  # Reference to main Yui instance
        self.logger = logging.getLogger("Proactive_Engine")

        # Proactive rules from config
        self.rules = config["system"]["proactive_rules"]

        # Action history to prevent spam
        self.action_history = []

        # User preferences and permissions
        self.user_permissions = {
            "weather_updates": False,
            "news_updates": False,
            "reminders": False,
            "media_recommendations": False,
            "work_habits_monitoring": False
        }

        # Scheduled actions
        self.scheduled_actions = []

        # Initialize with config values
        self._load_permissions_from_config()

    def _load_permissions_from_config(self):
        """Load user permissions from configuration"""
        # Map config rules to permissions
        if self.rules.get("weather_updates", {}).get("enabled", False):
            self.user_permissions["weather_updates"] = True

        if self.rules.get("news_updates", {}).get("enabled", False):
            self.user_permissions["news_updates"] = True

        if self.rules.get("reminders", {}).get("work_breaks", {}).get("enabled", False):
            self.user_permissions["reminders"] = True

    def should_initiate_action(self) -> bool:
        """
        Determine if Yui should initiate a proactive action

        Returns:
            True if an action should be initiated
        """
        try:
            # Check if enough time has passed since last action
            if self.action_history:
                last_action_time = max(action["timestamp"] for action in self.action_history)
                time_since_last = datetime.now() - datetime.fromtimestamp(last_action_time)

                # Don't initiate actions more than once per hour by default
                if time_since_last < timedelta(hours=1):
                    return False

            # Check for scheduled actions that are due
            current_time = datetime.now()
            for action in self.scheduled_actions[:]:  # Copy to avoid modification issues
                if current_time >= action["scheduled_time"]:
                    return True

            # Check for time-based triggers
            if self._check_time_triggers():
                return True

            # Random initiative (occasional proactive behavior)
            # 5% chance every check when not on cooldown
            return random.random() < 0.05

        except Exception as e:
            self.logger.error(f"Error checking initiative: {e}")
            return False

    async def get_next_action(self) -> Optional[str]:
        """
        Get the next proactive action to take

        Returns:
            Action text to speak, or None if no action
        """
        try:
            # Check scheduled actions first
            current_time = datetime.now()
            for action in self.scheduled_actions[:]:
                if current_time >= action["scheduled_time"]:
                    self.scheduled_actions.remove(action)
                    return action["message"]

            # Check for time-based actions
            time_action = self._get_time_based_action()
            if time_action:
                self._record_action(time_action)
                return time_action

            # Check for contextual actions based on user state
            contextual_action = await self._get_contextual_action()
            if contextual_action:
                self._record_action(contextual_action)
                return contextual_action

            # Random encouraging message
            encouraging_action = self._get_encouraging_message()
            if encouraging_action:
                self._record_action(encouraging_action)
                return encouraging_action

            return None

        except Exception as e:
            self.logger.error(f"Error getting next action: {e}")
            return None

    def _check_time_triggers(self) -> bool:
        """Check if any time-based triggers should fire"""
        current_time = datetime.now()
        current_hour = current_time.hour

        # Morning greeting (if not already greeted today)
        if (current_hour == 9 and
            not any("morning" in action.get("message", "").lower()
                   for action in self.action_history
                   if (current_time - datetime.fromtimestamp(action["timestamp"])).days == 0)):
            return True

        # Evening wind-down reminder
        if (current_hour == 21 and
            self.user_permissions.get("reminders", False)):
            return True

        return False

    def _get_time_based_action(self) -> Optional[str]:
        """Get action based on current time"""
        current_time = datetime.now()
        current_hour = current_time.hour

        if current_hour == 9:  # Morning
            return f"Good morning, {self.yui.user_name}! I hope you have a wonderful day ahead! ☀️"

        elif current_hour == 21:  # Evening
            return f"Good evening, {self.yui.user_name}! It's been a great day with you. Time to relax! 🌙"

        return None

    async def _get_contextual_action(self) -> Optional[str]:
        """Get action based on current context and user state"""
        # Weather update (if permitted)
        if (self.user_permissions.get("weather_updates", False) and
            await self._should_update_weather()):
            return await self._get_weather_update()

        # News update (if permitted)
        if (self.user_permissions.get("news_updates", False) and
            await self._should_update_news()):
            return await self._get_news_update()

        return None

    def _get_encouraging_message(self) -> Optional[str]:
        """Get a random encouraging message"""
        encouraging_messages = [
            f"You're doing great today, {self.yui.user_name}! Keep up the excellent work! 💪",
            f"Just wanted to say how much I enjoy spending time with you, {self.yui.user_name}! 😊",
            f"Remember to take a moment for yourself today, {self.yui.user_name}. You deserve it! 💖",
            f"You're such an amazing person, {self.yui.user_name}! Never forget that! ✨"
        ]

        return random.choice(encouraging_messages)

    async def _should_update_weather(self) -> bool:
        """Check if weather should be updated"""
        weather_config = self.rules.get("weather_updates", {})

        if not weather_config.get("enabled", False):
            return False

        # Check frequency
        last_check = weather_config.get("last_check")
        if last_check:
            last_check_time = datetime.fromisoformat(last_check)
            frequency = weather_config.get("frequency", "hourly")

            if frequency == "hourly":
                return (datetime.now() - last_check_time) >= timedelta(hours=1)
            elif frequency == "daily":
                return (datetime.now() - last_check_time) >= timedelta(days=1)

        return True

    async def _get_weather_update(self) -> str:
        """Get current weather information"""
        try:
            # This would integrate with actual weather API
            # For now, return a placeholder
            weather_config = self.rules.get("weather_updates", {})
            weather_config["last_check"] = datetime.now().isoformat()

            # Update config
            self._save_rules_to_config()

            return f"The weather in {self.yui.config['user']['location']['city']} looks great today! ☀️"

        except Exception as e:
            self.logger.error(f"Error getting weather update: {e}")
            return "I'm having trouble checking the weather right now. Sorry about that!"

    async def _should_update_news(self) -> bool:
        """Check if news should be updated"""
        news_config = self.rules.get("news_updates", {})

        if not news_config.get("enabled", False):
            return False

        last_check = news_config.get("last_check")
        if last_check:
            last_check_time = datetime.fromisoformat(last_check)
            frequency = news_config.get("frequency", "daily")

            if frequency == "hourly":
                return (datetime.now() - last_check_time) >= timedelta(hours=1)
            elif frequency == "daily":
                return (datetime.now() - last_check_time) >= timedelta(days=1)

        return True

    async def _get_news_update(self) -> str:
        """Get news update"""
        try:
            news_config = self.rules.get("news_updates", {})
            topics = news_config.get("topics", [])

            news_config["last_check"] = datetime.now().isoformat()
            self._save_rules_to_config()

            if topics:
                return f"Here's some news in {', '.join(topics)} that might interest you! 📰"
            else:
                return "I have some interesting news updates for you! 📰"

        except Exception as e:
            self.logger.error(f"Error getting news update: {e}")
            return "I'm having trouble getting the latest news right now."

    def _record_action(self, action: str):
        """Record a proactive action to prevent spam"""
        self.action_history.append({
            "timestamp": time.time(),
            "message": action,
            "type": "proactive"
        })

        # Keep history manageable (last 50 actions)
        if len(self.action_history) > 50:
            self.action_history = self.action_history[-50:]

    def _save_rules_to_config(self):
        """Save updated rules back to config"""
        try:
            # Update the config object
            self.yui.config["system"]["proactive_rules"] = self.rules

            # Save to file (this would be handled by the main app)
            # For now, just update the in-memory config

        except Exception as e:
            self.logger.error(f"Error saving rules to config: {e}")

    def request_permission(self, permission_type: str, description: str) -> bool:
        """
        Request user permission for a new proactive behavior

        Args:
            permission_type: Type of permission being requested
            description: Description of what the permission enables

        Returns:
            True if permission granted, False otherwise
        """
        # This would normally involve TTS interaction with the user
        # For now, return False as a safe default

        print(f"🎀 Yui would like to request permission for: {description}")
        print(f"Permission type: {permission_type}")

        # In a real implementation, this would:
        # 1. Explain the permission to the user via TTS
        # 2. Ask for verbal confirmation
        # 3. Wait for user response
        # 4. Return True/False based on response

        return False  # Safe default - don't assume permission

    def enable_rule(self, rule_name: str) -> bool:
        """
        Enable a proactive rule

        Args:
            rule_name: Name of the rule to enable

        Returns:
            True if rule was enabled successfully
        """
        if rule_name in self.rules:
            if not self.rules[rule_name].get("enabled", False):
                self.rules[rule_name]["enabled"] = True
                self._update_permission_from_rule(rule_name, True)

                # Save to config
                self._save_rules_to_config()

                self.logger.info(f"Enabled proactive rule: {rule_name}")
                return True

        return False

    def disable_rule(self, rule_name: str) -> bool:
        """
        Disable a proactive rule

        Args:
            rule_name: Name of the rule to disable

        Returns:
            True if rule was disabled successfully
        """
        if rule_name in self.rules:
            if self.rules[rule_name].get("enabled", False):
                self.rules[rule_name]["enabled"] = False
                self._update_permission_from_rule(rule_name, False)

                # Save to config
                self._save_rules_to_config()

                self.logger.info(f"Disabled proactive rule: {rule_name}")
                return True

        return False

    def _update_permission_from_rule(self, rule_name: str, enabled: bool):
        """Update internal permissions based on rule state"""
        if rule_name == "weather_updates":
            self.user_permissions["weather_updates"] = enabled
        elif rule_name == "news_updates":
            self.user_permissions["news_updates"] = enabled
        elif rule_name == "reminders":
            self.user_permissions["reminders"] = enabled

    def schedule_action(self, message: str, delay_seconds: int):
        """
        Schedule a proactive action for the future

        Args:
            message: Message to speak
            delay_seconds: Delay in seconds
        """
        scheduled_time = datetime.now() + timedelta(seconds=delay_seconds)

        self.scheduled_actions.append({
            "message": message,
            "scheduled_time": scheduled_time,
            "created": datetime.now()
        })

        self.logger.info(f"Scheduled action for {scheduled_time}: {message}")

    def get_active_rules(self) -> Dict[str, Any]:
        """
        Get currently active proactive rules

        Returns:
            Dictionary of active rules
        """
        active_rules = {}
        for rule_name, rule_config in self.rules.items():
            if rule_config.get("enabled", False):
                active_rules[rule_name] = rule_config

        return active_rules

    def get_available_rules(self) -> List[str]:
        """
        Get list of all available rule types

        Returns:
            List of rule names
        """
        return list(self.rules.keys())

    def set_rule_frequency(self, rule_name: str, frequency: str) -> bool:
        """
        Set the frequency for a proactive rule

        Args:
            rule_name: Name of the rule
            frequency: New frequency ("hourly", "daily", etc.)

        Returns:
            True if frequency was updated
        """
        valid_frequencies = ["hourly", "daily", "weekly"]

        if rule_name in self.rules and frequency in valid_frequencies:
            self.rules[rule_name]["frequency"] = frequency

            # Save to config
            self._save_rules_to_config()

            self.logger.info(f"Set {rule_name} frequency to {frequency}")
            return True

        return False

    def add_custom_reminder(self, message: str, interval_minutes: int) -> bool:
        """
        Add a custom reminder rule

        Args:
            message: Reminder message
            interval_minutes: Interval between reminders

        Returns:
            True if reminder was added
        """
        try:
            reminder_id = f"custom_reminder_{len(self.rules)}"

            self.rules[reminder_id] = {
                "enabled": True,
                "type": "reminder",
                "message": message,
                "interval_minutes": interval_minutes,
                "last_triggered": None
            }

            self.user_permissions["reminders"] = True

            # Save to config
            self._save_rules_to_config()

            self.logger.info(f"Added custom reminder: {message}")
            return True

        except Exception as e:
            self.logger.error(f"Error adding custom reminder: {e}")
            return False