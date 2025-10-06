"""
Memory Engine for Yui
Implements the Integrated Memory System:
1. Conversational Journal - Short-term memory with conversation summaries
2. Key-Fact Database - Long-term memory with structured facts about the user
"""
import json
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path
import re


class MemoryEngine:
    """
    Manages Yui's memory systems
    Stores conversation history and learned facts about the user
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        
        # Paths
        self.journal_path = Path(self.config.get('memory.journal_path', 'data/memory/journal.json'))
        self.facts_path = Path(self.config.get('memory.facts_path', 'data/memory/facts.json'))
        
        # Ensure directories exist
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing memory
        self.journal = self._load_journal()
        self.facts = self._load_facts()
        
        # Current session
        self.current_session = {
            'start_time': datetime.now().isoformat(),
            'turns': []
        }
    
    def _load_journal(self) -> List[Dict]:
        """Load conversational journal from disk"""
        if self.journal_path.exists():
            with open(self.journal_path, 'r') as f:
                return json.load(f)
        return []
    
    def _save_journal(self) -> None:
        """Save conversational journal to disk"""
        # Keep only the last N entries
        max_entries = self.config.get('memory.max_journal_entries', 100)
        if len(self.journal) > max_entries:
            self.journal = self.journal[-max_entries:]
        
        with open(self.journal_path, 'w') as f:
            json.dump(self.journal, f, indent=2)
    
    def _load_facts(self) -> Dict[str, Any]:
        """Load key facts database from disk"""
        if self.facts_path.exists():
            with open(self.facts_path, 'r') as f:
                return json.load(f)
        return {
            'personal': {},
            'preferences': {},
            'habits': {},
            'relationships': {},
            'goals': {},
            'history': []
        }
    
    def _save_facts(self) -> None:
        """Save key facts database to disk"""
        with open(self.facts_path, 'w') as f:
            json.dump(self.facts, f, indent=2)
    
    def add_conversation_turn(
        self,
        user_input: str,
        assistant_response: str,
        context: Optional[Dict] = None
    ) -> None:
        """
        Add a conversation turn to the current session
        
        Args:
            user_input: What the user said
            assistant_response: How Yui responded
            context: Optional context (emotion, location, etc.)
        """
        turn = {
            'timestamp': datetime.now().isoformat(),
            'user': user_input,
            'assistant': assistant_response,
            'context': context or {}
        }
        
        self.current_session['turns'].append(turn)
    
    def end_session(self, summary: Optional[str] = None) -> None:
        """
        End the current session and save to journal
        
        Args:
            summary: Optional summary of the conversation
        """
        if not self.current_session['turns']:
            return
        
        session_entry = {
            'start_time': self.current_session['start_time'],
            'end_time': datetime.now().isoformat(),
            'summary': summary or self._auto_summarize(),
            'turn_count': len(self.current_session['turns']),
            'turns': self.current_session['turns']
        }
        
        self.journal.append(session_entry)
        self._save_journal()
        
        # Extract and save any new facts
        self._extract_and_save_facts(self.current_session['turns'])
        
        # Reset current session
        self.current_session = {
            'start_time': datetime.now().isoformat(),
            'turns': []
        }
    
    def _auto_summarize(self) -> str:
        """Create a simple automatic summary of the session"""
        turns = self.current_session['turns']
        if not turns:
            return "Empty conversation"
        
        # Extract key topics from user messages
        user_messages = [turn['user'] for turn in turns]
        combined = " ".join(user_messages)
        
        # Simple keyword extraction
        words = combined.lower().split()
        common_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'])
        keywords = [w for w in words if len(w) > 4 and w not in common_words]
        
        if keywords:
            top_keywords = list(set(keywords))[:5]
            return f"Discussed: {', '.join(top_keywords)}"
        
        return f"Conversation with {len(turns)} exchanges"
    
    def _extract_and_save_facts(self, turns: List[Dict]) -> None:
        """
        Extract facts from conversation turns and save to facts database
        Uses simple pattern matching (can be enhanced with LLM)
        """
        for turn in turns:
            user_input = turn['user'].lower()
            
            # Pattern: "I like/love X"
            like_pattern = r"i (?:like|love|enjoy|prefer) (.*?)(?:\.|$|,)"
            matches = re.findall(like_pattern, user_input)
            for match in matches:
                self._add_preference('likes', match.strip())
            
            # Pattern: "I don't like/hate X"
            dislike_pattern = r"i (?:don't like|hate|dislike) (.*?)(?:\.|$|,)"
            matches = re.findall(dislike_pattern, user_input)
            for match in matches:
                self._add_preference('dislikes', match.strip())
            
            # Pattern: "My name is X"
            name_pattern = r"my name is (\w+)"
            matches = re.findall(name_pattern, user_input)
            if matches:
                self.facts['personal']['name'] = matches[0]
            
            # Pattern: "I work at/as X"
            work_pattern = r"i work (?:at|as|for) (.*?)(?:\.|$|,)"
            matches = re.findall(work_pattern, user_input)
            if matches:
                self.facts['personal']['work'] = matches[0].strip()
        
        self._save_facts()
    
    def _add_preference(self, category: str, item: str) -> None:
        """Add a preference to the facts database"""
        if category not in self.facts['preferences']:
            self.facts['preferences'][category] = []
        
        if item not in self.facts['preferences'][category]:
            self.facts['preferences'][category].append(item)
    
    def add_fact(self, category: str, key: str, value: Any) -> None:
        """
        Manually add a fact to the database
        
        Args:
            category: Category (personal, preferences, habits, etc.)
            key: Fact key
            value: Fact value
        """
        if category not in self.facts:
            self.facts[category] = {}
        
        self.facts[category][key] = value
        self._save_facts()
    
    def get_fact(self, category: str, key: str, default: Any = None) -> Any:
        """Get a specific fact from the database"""
        if category in self.facts:
            return self.facts[category].get(key, default)
        return default
    
    def get_relevant_context(self, query: str, max_entries: int = 3) -> str:
        """
        Get relevant memory context for a query
        
        Args:
            query: The user's current input
            max_entries: Maximum number of journal entries to include
        
        Returns:
            Formatted context string
        """
        context_parts = []
        
        # Add relevant facts
        query_lower = query.lower()
        
        # Check for preference-related queries
        if any(word in query_lower for word in ['like', 'prefer', 'favorite', 'enjoy']):
            if 'preferences' in self.facts and self.facts['preferences']:
                prefs = self.facts['preferences']
                context_parts.append(f"User preferences: {json.dumps(prefs)}")
        
        # Check for personal info queries
        if any(word in query_lower for word in ['my', 'me', 'i']):
            if 'personal' in self.facts and self.facts['personal']:
                personal = self.facts['personal']
                context_parts.append(f"Personal info: {json.dumps(personal)}")
        
        # Add recent conversation context
        if self.journal:
            recent_sessions = self.journal[-max_entries:]
            summaries = [f"- {s['summary']}" for s in recent_sessions]
            context_parts.append("Recent conversations:\n" + "\n".join(summaries))
        
        return "\n\n".join(context_parts) if context_parts else ""
    
    def search_memory(self, keyword: str) -> List[Dict]:
        """
        Search through memory for specific keywords
        
        Args:
            keyword: Keyword to search for
        
        Returns:
            List of matching journal entries
        """
        keyword_lower = keyword.lower()
        matches = []
        
        for entry in self.journal:
            # Search in summary
            if keyword_lower in entry['summary'].lower():
                matches.append(entry)
                continue
            
            # Search in conversation turns
            for turn in entry.get('turns', []):
                if keyword_lower in turn['user'].lower() or keyword_lower in turn['assistant'].lower():
                    matches.append(entry)
                    break
        
        return matches
    
    def get_user_profile(self) -> Dict[str, Any]:
        """Get a complete user profile from facts database"""
        return self.facts.copy()
    
    def clear_journal(self) -> None:
        """Clear the conversational journal (use with caution!)"""
        self.journal = []
        self._save_journal()
    
    def clear_facts(self) -> None:
        """Clear the facts database (use with caution!)"""
        self.facts = {
            'personal': {},
            'preferences': {},
            'habits': {},
            'relationships': {},
            'goals': {},
            'history': []
        }
        self._save_facts()
