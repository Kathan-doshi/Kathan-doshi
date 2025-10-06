"""
Memory Manager for Yui AI Companion

Manages conversational memory, key facts extraction, and context retention.
Provides both short-term conversation context and long-term user knowledge.
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

class MemoryManager:
    """
    Memory Manager for Yui's conversation and fact storage

    Handles both short-term conversational context and long-term user knowledge.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Memory_Manager")

        # Memory configuration
        self.journal_path = config["system"]["memory"]["conversational_journal_path"]
        self.facts_path = config["system"]["memory"]["key_facts_path"]
        self.max_journal_entries = config["system"]["memory"]["max_journal_entries"]

        # Memory storage
        self.conversational_journal = []
        self.key_facts = {}

        # Short-term context (recent interactions)
        self.short_term_context = []

        # Load existing memory
        self._load_memory()

        # Fact extraction patterns
        self.fact_patterns = {
            "preferences": [
                r"(?:I like|I love|I prefer|I enjoy).+",
                r"(?:I hate|I dislike|I don't like).+",
                r"(?:My favorite).+",
                r"(?:I'm allergic to|I can't eat).+"
            ],
            "schedule": [
                r"(?:I work|I study|I go to).+(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)",
                r"(?:I have|I need to).+(?:tomorrow|today|this week|next week)",
                r"(?:My schedule|I'm busy).+"
            ],
            "personal_info": [
                r"(?:I am|I'm|My name|I live in|I work at).+",
                r"(?:My birthday|I was born).+",
                r"(?:My phone|My email).+"
            ]
        }

    def _load_memory(self):
        """Load existing memory from files"""
        try:
            # Load conversational journal
            if os.path.exists(self.journal_path):
                with open(self.journal_path, 'r') as f:
                    self.conversational_journal = json.load(f)
                self.logger.info(f"Loaded {len(self.conversational_journal)} journal entries")

            # Load key facts
            if os.path.exists(self.facts_path):
                with open(self.facts_path, 'r') as f:
                    self.key_facts = json.load(f)
                self.logger.info(f"Loaded {len(self.key_facts)} key facts")

        except Exception as e:
            self.logger.error(f"Error loading memory: {e}")
            # Initialize empty memory structures
            self.conversational_journal = []
            self.key_facts = {}

    async def save_state(self):
        """Save current memory state to files"""
        try:
            # Ensure directories exist
            os.makedirs(os.path.dirname(self.journal_path), exist_ok=True)
            os.makedirs(os.path.dirname(self.facts_path), exist_ok=True)

            # Save conversational journal
            with open(self.journal_path, 'w') as f:
                json.dump(self.conversational_journal, f, indent=2)

            # Save key facts
            with open(self.facts_path, 'w') as f:
                json.dump(self.key_facts, f, indent=2)

            self.logger.info("Memory state saved successfully")

        except Exception as e:
            self.logger.error(f"Error saving memory state: {e}")

    async def add_interaction(self, user_input: str, yui_response: str, emotion_state: Dict[str, str]):
        """
        Add a new interaction to memory

        Args:
            user_input: User's message
            yui_response: Yui's response
            emotion_state: Detected emotional state
        """
        try:
            # Create journal entry
            entry = {
                "timestamp": datetime.now().isoformat(),
                "user_input": user_input,
                "yui_response": yui_response,
                "emotion_state": emotion_state,
                "interaction_type": "conversation"
            }

            # Add to journal
            self.conversational_journal.append(entry)

            # Maintain journal size limit
            if len(self.conversational_journal) > self.max_journal_entries:
                # Remove oldest entries
                self.conversational_journal = self.conversational_journal[-self.max_journal_entries:]

            # Extract potential facts
            await self._extract_facts(user_input, yui_response)

            # Update short-term context
            self._update_short_term_context(entry)

        except Exception as e:
            self.logger.error(f"Error adding interaction to memory: {e}")

    def _update_short_term_context(self, entry: Dict[str, Any]):
        """Update short-term context with recent interactions"""
        # Keep last 10 interactions for immediate context
        self.short_term_context.append(entry)

        if len(self.short_term_context) > 10:
            self.short_term_context = self.short_term_context[-10:]

    async def _extract_facts(self, user_input: str, yui_response: str):
        """Extract potential key facts from interaction"""
        try:
            import re

            # Combine user input and response for fact extraction
            full_text = f"{user_input} {yui_response}".lower()

            extracted_facts = []

            # Check each pattern category
            for category, patterns in self.fact_patterns.items():
                for pattern in patterns:
                    matches = re.findall(pattern, full_text, re.IGNORECASE)
                    for match in matches:
                        fact = {
                            "text": match.strip(),
                            "category": category,
                            "extracted_from": "conversation",
                            "timestamp": datetime.now().isoformat(),
                            "confidence": 0.7  # Placeholder confidence score
                        }
                        extracted_facts.append(fact)

            # Add extracted facts to key facts storage
            for fact in extracted_facts:
                fact_key = fact["text"][:100]  # Use first 100 chars as key

                if fact_key not in self.key_facts:
                    self.key_facts[fact_key] = fact
                    self.logger.debug(f"Extracted new fact: {fact['text'][:50]}...")

        except Exception as e:
            self.logger.error(f"Error extracting facts: {e}")

    def get_recent_context(self, max_entries: int = 5) -> str:
        """
        Get recent conversation context for LLM prompting

        Args:
            max_entries: Maximum number of recent entries to include

        Returns:
            Formatted context string
        """
        if not self.short_term_context:
            return "No recent conversation context available."

        context_lines = []
        for entry in self.short_term_context[-max_entries:]:
            # Format each entry
            timestamp = datetime.fromisoformat(entry["timestamp"]).strftime("%H:%M")
            user_text = entry["user_input"][:100] + "..." if len(entry["user_input"]) > 100 else entry["user_input"]
            yui_text = entry["yui_response"][:100] + "..." if len(entry["yui_response"]) > 100 else entry["yui_response"]

            context_lines.append(f"[{timestamp}] User: {user_text}")
            context_lines.append(f"[{timestamp}] Yui: {yui_text}")

        return "\n".join(context_lines)

    def get_user_facts(self, category: Optional[str] = None) -> Dict[str, Any]:
        """
        Get stored facts about the user

        Args:
            category: Specific category to filter by (optional)

        Returns:
            Dictionary of user facts
        """
        if category:
            return {k: v for k, v in self.key_facts.items() if v.get("category") == category}
        else:
            return self.key_facts.copy()

    def add_fact(self, fact_text: str, category: str, source: str = "manual"):
        """
        Manually add a fact to memory

        Args:
            fact_text: The fact text
            category: Fact category
            source: Source of the fact
        """
        fact_key = fact_text[:100]

        fact = {
            "text": fact_text,
            "category": category,
            "extracted_from": source,
            "timestamp": datetime.now().isoformat(),
            "confidence": 1.0  # High confidence for manual facts
        }

        self.key_facts[fact_key] = fact
        self.logger.info(f"Added manual fact: {fact_text}")

    def remove_fact(self, fact_key: str) -> bool:
        """
        Remove a fact from memory

        Args:
            fact_key: Key of the fact to remove

        Returns:
            True if fact was removed
        """
        if fact_key in self.key_facts:
            removed_fact = self.key_facts.pop(fact_key)
            self.logger.info(f"Removed fact: {removed_fact['text'][:50]}...")
            return True

        return False

    def search_facts(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for facts matching a query

        Args:
            query: Search query

        Returns:
            List of matching facts
        """
        query_lower = query.lower()
        matching_facts = []

        for fact in self.key_facts.values():
            if (query_lower in fact["text"].lower() or
                query_lower in fact["category"].lower()):
                matching_facts.append(fact)

        return matching_facts

    def get_conversation_summary(self, days: int = 7) -> str:
        """
        Get a summary of conversations over the specified period

        Args:
            days: Number of days to look back

        Returns:
            Summary text
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # Filter entries within the time period
        recent_entries = [
            entry for entry in self.conversational_journal
            if datetime.fromisoformat(entry["timestamp"]) >= cutoff_date
        ]

        if not recent_entries:
            return f"No conversations found in the last {days} days."

        # Analyze the conversations
        total_interactions = len(recent_entries)
        emotion_counts = {}

        for entry in recent_entries:
            emotion = entry.get("emotion_state", {}).get("overall", "neutral")
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1

        # Build summary
        summary_parts = [
            f"Conversation Summary (Last {days} days):",
            f"Total interactions: {total_interactions}",
            "Emotional breakdown:"
        ]

        for emotion, count in emotion_counts.items():
            percentage = (count / total_interactions) * 100
            summary_parts.append(f"  - {emotion.title()}: {count} ({percentage".1f"}%)")

        return "\n".join(summary_parts)

    def clear_old_entries(self, days_to_keep: int = 30):
        """
        Clear old journal entries beyond the specified retention period

        Args:
            days_to_keep: Number of days of history to retain
        """
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        original_count = len(self.conversational_journal)

        self.conversational_journal = [
            entry for entry in self.conversational_journal
            if datetime.fromisoformat(entry["timestamp"]) >= cutoff_date
        ]

        removed_count = original_count - len(self.conversational_journal)

        if removed_count > 0:
            self.logger.info(f"Cleared {removed_count} old journal entries")
        else:
            self.logger.info("No old entries to clear")

    def get_memory_stats(self) -> Dict[str, Any]:
        """
        Get statistics about current memory usage

        Returns:
            Dictionary with memory statistics
        """
        return {
            "journal_entries": len(self.conversational_journal),
            "key_facts": len(self.key_facts),
            "short_term_context": len(self.short_term_context),
            "categories": list(set(fact.get("category", "unknown")
                                 for fact in self.key_facts.values())),
            "oldest_entry": (datetime.fromisoformat(self.conversational_journal[0]["timestamp"])
                           if self.conversational_journal else None),
            "newest_entry": (datetime.fromisoformat(self.conversational_journal[-1]["timestamp"])
                           if self.conversational_journal else None)
        }

    def export_memory(self, export_path: str) -> bool:
        """
        Export all memory data to a file

        Args:
            export_path: Path to export memory data

        Returns:
            True if export successful
        """
        try:
            export_data = {
                "conversational_journal": self.conversational_journal,
                "key_facts": self.key_facts,
                "export_timestamp": datetime.now().isoformat(),
                "stats": self.get_memory_stats()
            }

            with open(export_path, 'w') as f:
                json.dump(export_data, f, indent=2)

            self.logger.info(f"Memory exported to {export_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error exporting memory: {e}")
            return False

    def import_memory(self, import_path: str) -> bool:
        """
        Import memory data from a file

        Args:
            import_path: Path to memory data file

        Returns:
            True if import successful
        """
        try:
            with open(import_path, 'r') as f:
                import_data = json.load(f)

            # Validate import data structure
            if not all(key in import_data for key in ["conversational_journal", "key_facts"]):
                self.logger.error("Invalid memory import file format")
                return False

            # Import the data
            self.conversational_journal = import_data["conversational_journal"]
            self.key_facts = import_data["key_facts"]

            # Update short-term context
            self.short_term_context = self.conversational_journal[-10:] if self.conversational_journal else []

            self.logger.info(f"Memory imported from {import_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error importing memory: {e}")
            return False