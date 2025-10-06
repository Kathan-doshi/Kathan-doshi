"""
Memory Manager for Yui AI Companion
Handles conversational journal, key-fact database, and memory retrieval.
"""

import json
import os
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import threading
import time
from dataclasses import dataclass, asdict
import hashlib

@dataclass
class ConversationEntry:
    """Represents a single conversation entry"""
    timestamp: str
    user_input: str
    yui_response: str
    emotion_context: Dict[str, Any]
    summary: str
    duration_seconds: float
    conversation_id: str

@dataclass
class UserFact:
    """Represents a key fact about the user"""
    fact_id: str
    content: str
    category: str
    confidence: float
    source_conversation_id: str
    created_at: str
    last_confirmed: str
    confirmation_count: int

class MemoryManager:
    """Manages Yui's memory systems including conversations and user facts"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # Memory configuration
        self.journal_max_entries = self.config.get('memory.journal_max_entries', 1000)
        self.fact_database_path = self.config.get('memory.fact_database_path', 'data/user_facts.json')
        self.conversation_history_path = self.config.get('memory.conversation_history_path', 'data/conversations.json')
        
        # In-memory storage
        self.conversation_journal: List[ConversationEntry] = []
        self.user_facts: List[UserFact] = []
        self.current_conversation_id: Optional[str] = None
        self.conversation_start_time: Optional[datetime] = None
        
        # Fact categories
        self.fact_categories = [
            'preferences', 'personal_info', 'relationships', 'work', 'hobbies',
            'goals', 'dislikes', 'health', 'schedule', 'memories', 'other'
        ]
        
        # Thread safety
        self.memory_lock = threading.Lock()
        
        # Auto-save thread
        self.auto_save_enabled = True
        self.auto_save_thread = threading.Thread(target=self._auto_save_loop, daemon=True)
        self.auto_save_thread.start()
        
        # Load existing data
        self._ensure_data_directory()
        self._load_conversation_history()
        self._load_user_facts()
    
    def _ensure_data_directory(self) -> None:
        """Ensure data directory exists"""
        os.makedirs('data', exist_ok=True)
    
    def _load_conversation_history(self) -> None:
        """Load conversation history from file"""
        try:
            if os.path.exists(self.conversation_history_path):
                with open(self.conversation_history_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.conversation_journal = [
                    ConversationEntry(**entry) for entry in data
                ]
                
                self.logger.info(f"Loaded {len(self.conversation_journal)} conversation entries")
            else:
                self.logger.info("No existing conversation history found")
                
        except Exception as e:
            self.logger.error(f"Error loading conversation history: {e}")
            self.conversation_journal = []
    
    def _load_user_facts(self) -> None:
        """Load user facts from file"""
        try:
            if os.path.exists(self.fact_database_path):
                with open(self.fact_database_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.user_facts = [
                    UserFact(**fact) for fact in data
                ]
                
                self.logger.info(f"Loaded {len(self.user_facts)} user facts")
            else:
                self.logger.info("No existing user facts found")
                
        except Exception as e:
            self.logger.error(f"Error loading user facts: {e}")
            self.user_facts = []
    
    def _save_conversation_history(self) -> None:
        """Save conversation history to file"""
        try:
            with self.memory_lock:
                data = [asdict(entry) for entry in self.conversation_journal]
                
                with open(self.conversation_history_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                self.logger.debug("Conversation history saved")
                
        except Exception as e:
            self.logger.error(f"Error saving conversation history: {e}")
    
    def _save_user_facts(self) -> None:
        """Save user facts to file"""
        try:
            with self.memory_lock:
                data = [asdict(fact) for fact in self.user_facts]
                
                with open(self.fact_database_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                self.logger.debug("User facts saved")
                
        except Exception as e:
            self.logger.error(f"Error saving user facts: {e}")
    
    def _auto_save_loop(self) -> None:
        """Auto-save memory data periodically"""
        while self.auto_save_enabled:
            try:
                time.sleep(60)  # Save every minute
                self._save_conversation_history()
                self._save_user_facts()
            except Exception as e:
                self.logger.error(f"Error in auto-save loop: {e}")
    
    def start_conversation(self) -> str:
        """Start a new conversation and return conversation ID"""
        self.current_conversation_id = self._generate_conversation_id()
        self.conversation_start_time = datetime.now()
        
        self.logger.info(f"Started new conversation: {self.current_conversation_id}")
        return self.current_conversation_id
    
    def end_conversation(self) -> None:
        """End the current conversation"""
        if self.current_conversation_id:
            self.logger.info(f"Ended conversation: {self.current_conversation_id}")
            self.current_conversation_id = None
            self.conversation_start_time = None
    
    def _generate_conversation_id(self) -> str:
        """Generate a unique conversation ID"""
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:8]
    
    def add_conversation_entry(self, user_input: str, yui_response: str, 
                            emotion_context: Dict[str, Any], summary: str) -> None:
        """Add a new conversation entry to the journal"""
        try:
            if not self.current_conversation_id:
                self.start_conversation()
            
            duration = 0.0
            if self.conversation_start_time:
                duration = (datetime.now() - self.conversation_start_time).total_seconds()
            
            entry = ConversationEntry(
                timestamp=datetime.now().isoformat(),
                user_input=user_input,
                yui_response=yui_response,
                emotion_context=emotion_context,
                summary=summary,
                duration_seconds=duration,
                conversation_id=self.current_conversation_id
            )
            
            with self.memory_lock:
                self.conversation_journal.append(entry)
                
                # Maintain maximum journal size
                if len(self.conversation_journal) > self.journal_max_entries:
                    # Remove oldest entries but keep recent ones
                    entries_to_remove = len(self.conversation_journal) - self.journal_max_entries
                    self.conversation_journal = self.conversation_journal[entries_to_remove:]
            
            self.logger.debug(f"Added conversation entry: {user_input[:50]}...")
            
        except Exception as e:
            self.logger.error(f"Error adding conversation entry: {e}")
    
    def add_user_fact(self, content: str, category: str = 'other', 
                     confidence: float = 1.0) -> str:
        """Add a new user fact"""
        try:
            # Generate fact ID
            fact_id = hashlib.md5(content.encode()).hexdigest()[:8]
            
            # Check if fact already exists
            existing_fact = self.get_fact_by_id(fact_id)
            if existing_fact:
                # Update confirmation count
                existing_fact.confirmation_count += 1
                existing_fact.last_confirmed = datetime.now().isoformat()
                existing_fact.confidence = min(1.0, existing_fact.confidence + 0.1)
                self.logger.info(f"Confirmed existing fact: {content}")
                return fact_id
            
            # Validate category
            if category not in self.fact_categories:
                category = 'other'
            
            # Create new fact
            fact = UserFact(
                fact_id=fact_id,
                content=content,
                category=category,
                confidence=confidence,
                source_conversation_id=self.current_conversation_id or 'unknown',
                created_at=datetime.now().isoformat(),
                last_confirmed=datetime.now().isoformat(),
                confirmation_count=1
            )
            
            with self.memory_lock:
                self.user_facts.append(fact)
            
            self.logger.info(f"Added new user fact: {content}")
            return fact_id
            
        except Exception as e:
            self.logger.error(f"Error adding user fact: {e}")
            return ""
    
    def get_fact_by_id(self, fact_id: str) -> Optional[UserFact]:
        """Get a user fact by ID"""
        for fact in self.user_facts:
            if fact.fact_id == fact_id:
                return fact
        return None
    
    def search_facts(self, query: str, category: Optional[str] = None, 
                    limit: int = 10) -> List[UserFact]:
        """Search user facts by content"""
        try:
            query_lower = query.lower()
            matching_facts = []
            
            for fact in self.user_facts:
                # Check category filter
                if category and fact.category != category:
                    continue
                
                # Check content match
                if query_lower in fact.content.lower():
                    matching_facts.append(fact)
            
            # Sort by confidence and recency
            matching_facts.sort(
                key=lambda f: (f.confidence, f.confirmation_count, f.last_confirmed),
                reverse=True
            )
            
            return matching_facts[:limit]
            
        except Exception as e:
            self.logger.error(f"Error searching facts: {e}")
            return []
    
    def get_facts_by_category(self, category: str) -> List[UserFact]:
        """Get all facts in a specific category"""
        return [fact for fact in self.user_facts if fact.category == category]
    
    def get_recent_conversations(self, hours: int = 24, limit: int = 10) -> List[ConversationEntry]:
        """Get recent conversation entries"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            cutoff_str = cutoff_time.isoformat()
            
            recent_entries = [
                entry for entry in self.conversation_journal
                if entry.timestamp > cutoff_str
            ]
            
            # Sort by timestamp (most recent first)
            recent_entries.sort(key=lambda e: e.timestamp, reverse=True)
            
            return recent_entries[:limit]
            
        except Exception as e:
            self.logger.error(f"Error getting recent conversations: {e}")
            return []
    
    def get_conversation_context(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent conversation context for LLM"""
        try:
            recent_entries = self.get_recent_conversations(hours=2, limit=limit)
            
            context = []
            for entry in reversed(recent_entries):  # Chronological order
                context.append({
                    'user': entry.user_input,
                    'assistant': entry.yui_response,
                    'emotion': entry.emotion_context.get('primary_emotion', 'neutral'),
                    'timestamp': entry.timestamp
                })
            
            return context
            
        except Exception as e:
            self.logger.error(f"Error getting conversation context: {e}")
            return []
    
    def get_relevant_facts_for_context(self, user_input: str, limit: int = 5) -> List[str]:
        """Get relevant user facts based on current input"""
        try:
            # Extract keywords from user input
            keywords = self._extract_keywords(user_input)
            
            relevant_facts = []
            fact_scores = []
            
            for fact in self.user_facts:
                score = 0
                fact_content_lower = fact.content.lower()
                
                # Score based on keyword matches
                for keyword in keywords:
                    if keyword in fact_content_lower:
                        score += fact.confidence * (1 + fact.confirmation_count * 0.1)
                
                if score > 0:
                    fact_scores.append((fact, score))
            
            # Sort by score
            fact_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Return top facts
            for fact, score in fact_scores[:limit]:
                relevant_facts.append(fact.content)
            
            return relevant_facts
            
        except Exception as e:
            self.logger.error(f"Error getting relevant facts: {e}")
            return []
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text for fact matching"""
        # Simple keyword extraction (can be enhanced with NLP)
        import re
        
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
        }
        
        # Extract words
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out stop words and short words
        keywords = [word for word in words if len(word) > 2 and word not in stop_words]
        
        return keywords
    
    def update_fact(self, fact_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing user fact"""
        try:
            fact = self.get_fact_by_id(fact_id)
            if not fact:
                return False
            
            # Update allowed fields
            allowed_fields = ['content', 'category', 'confidence']
            for field, value in updates.items():
                if field in allowed_fields and hasattr(fact, field):
                    setattr(fact, field, value)
            
            fact.last_confirmed = datetime.now().isoformat()
            
            self.logger.info(f"Updated fact {fact_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating fact {fact_id}: {e}")
            return False
    
    def delete_fact(self, fact_id: str) -> bool:
        """Delete a user fact"""
        try:
            with self.memory_lock:
                original_count = len(self.user_facts)
                self.user_facts = [fact for fact in self.user_facts if fact.fact_id != fact_id]
                
                if len(self.user_facts) < original_count:
                    self.logger.info(f"Deleted fact {fact_id}")
                    return True
                else:
                    self.logger.warning(f"Fact {fact_id} not found for deletion")
                    return False
                    
        except Exception as e:
            self.logger.error(f"Error deleting fact {fact_id}: {e}")
            return False
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get memory usage statistics"""
        try:
            total_conversations = len(self.conversation_journal)
            total_facts = len(self.user_facts)
            
            # Fact distribution by category
            category_counts = {}
            for fact in self.user_facts:
                category_counts[fact.category] = category_counts.get(fact.category, 0) + 1
            
            # Recent activity
            recent_conversations = len(self.get_recent_conversations(hours=24))
            
            # Average confidence
            avg_confidence = 0.0
            if self.user_facts:
                avg_confidence = sum(fact.confidence for fact in self.user_facts) / len(self.user_facts)
            
            return {
                'total_conversations': total_conversations,
                'total_facts': total_facts,
                'recent_conversations_24h': recent_conversations,
                'fact_categories': category_counts,
                'average_fact_confidence': avg_confidence,
                'current_conversation_id': self.current_conversation_id
            }
            
        except Exception as e:
            self.logger.error(f"Error getting memory statistics: {e}")
            return {}
    
    def export_memory_data(self, export_path: str) -> bool:
        """Export all memory data to a file"""
        try:
            export_data = {
                'conversations': [asdict(entry) for entry in self.conversation_journal],
                'user_facts': [asdict(fact) for fact in self.user_facts],
                'export_timestamp': datetime.now().isoformat(),
                'statistics': self.get_memory_statistics()
            }
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Memory data exported to {export_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting memory data: {e}")
            return False
    
    def cleanup(self) -> None:
        """Clean up and save all memory data"""
        self.auto_save_enabled = False
        if hasattr(self, 'auto_save_thread'):
            self.auto_save_thread.join(timeout=2)
        
        # Final save
        self._save_conversation_history()
        self._save_user_facts()
        
        self.logger.info("Memory Manager cleaned up")