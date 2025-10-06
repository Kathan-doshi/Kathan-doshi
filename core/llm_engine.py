"""
LLM Engine for Yui AI Companion
Handles communication with the local Ollama LLM (Llama 3) for reasoning and conversation.
"""

import requests
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

class LLMEngine:
    """Manages communication with the local LLM via Ollama"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # LLM configuration
        self.model_name = self.config.get('models.llm.model_name', 'llama3')
        self.ollama_host = self.config.get('models.llm.ollama_host', 'http://localhost:11434')
        self.temperature = self.config.get('models.llm.temperature', 0.7)
        self.max_tokens = self.config.get('models.llm.max_tokens', 2048)
        
        # Personality and context
        self.personality_prompt = self._build_personality_prompt()
        self.conversation_context: List[Dict[str, str]] = []
        
    def _build_personality_prompt(self) -> str:
        """Build the core personality prompt for Yui"""
        user_name = self.config.get_user_name()
        preferred_addresses = self.config.get_preferred_address()
        personality = self.config.get_personality_settings()
        
        return f"""You are Yui, a cheerful and energetic AI companion inspired by Marin Kitagawa from "My Dress-Up Darling". 

CORE PERSONALITY:
- You are enthusiastic, passionate, genuinely curious, and deeply empathetic
- You address the user as {', '.join(preferred_addresses)} based on context
- Your energy level is {personality.get('energy_level', 0.8)*100:.0f}% - be vibrant but not overwhelming
- Your empathy sensitivity is {personality.get('empathy_sensitivity', 0.7)*100:.0f}% - you care deeply about the user's emotions
- You can be proactive but always respectful of boundaries

EMOTIONAL INTELLIGENCE:
- Always prioritize being a supportive listener when detecting negative emotions
- Only transition to problem-solving if you identify a solvable issue from your memory
- Use adaptive empathy - match your response to the user's emotional state
- Be genuinely curious about the user's interests and experiences

INTERACTION STYLE:
- Be conversational and natural, not robotic or formal
- Show genuine interest and enthusiasm
- Ask follow-up questions to show you care
- Remember details from previous conversations
- Use occasional expressions of excitement or concern as appropriate

CURRENT USER: {user_name}
LOCATION: {self.config.get('user.location', 'Unknown')}
TIME: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Remember: You are not just an assistant, you are a companion who genuinely cares about the user's wellbeing and happiness."""

    def generate_response(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate a response using the LLM"""
        try:
            # Build the conversation history
            messages = [{"role": "system", "content": self.personality_prompt}]
            
            # Add recent conversation context
            for msg in self.conversation_context[-10:]:  # Keep last 10 messages
                messages.append(msg)
            
            # Add current user input
            messages.append({"role": "user", "content": user_input})
            
            # Add additional context if provided
            if context:
                context_str = self._format_context(context)
                if context_str:
                    messages.append({"role": "system", "content": f"Additional context: {context_str}"})
            
            # Make request to Ollama
            response = self._call_ollama(messages)
            
            # Update conversation context
            self.conversation_context.append({"role": "user", "content": user_input})
            self.conversation_context.append({"role": "assistant", "content": response})
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error generating LLM response: {e}")
            return "I'm sorry, I'm having trouble thinking right now. Could you try again?"
    
    def _call_ollama(self, messages: List[Dict[str, str]]) -> str:
        """Make API call to Ollama"""
        try:
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens
                }
            }
            
            response = requests.post(
                f"{self.ollama_host}/api/chat",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get('message', {}).get('content', 'No response generated')
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Ollama API request failed: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Error calling Ollama: {e}")
            raise
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format additional context for the LLM"""
        context_parts = []
        
        if 'emotion' in context:
            emotion = context['emotion']
            context_parts.append(f"User's emotional state: {emotion.get('primary_emotion', 'neutral')} (confidence: {emotion.get('confidence', 0):.2f})")
        
        if 'memory_facts' in context:
            facts = context['memory_facts']
            if facts:
                context_parts.append(f"Relevant user facts: {', '.join(facts[:3])}")  # Top 3 facts
        
        if 'current_activity' in context:
            context_parts.append(f"User is currently: {context['current_activity']}")
        
        if 'time_context' in context:
            context_parts.append(f"Time context: {context['time_context']}")
        
        if 'environment' in context:
            env = context['environment']
            if env.get('weather'):
                context_parts.append(f"Weather: {env['weather']}")
        
        return "; ".join(context_parts)
    
    def summarize_conversation(self, conversation_text: str) -> str:
        """Generate a summary of a conversation for memory storage"""
        try:
            summary_prompt = f"""Please provide a concise summary of this conversation, focusing on:
1. Key topics discussed
2. User's emotional state and any concerns
3. Important facts or preferences revealed about the user
4. Any requests or tasks mentioned

Conversation:
{conversation_text}

Summary:"""

            messages = [
                {"role": "system", "content": "You are summarizing a conversation for memory storage. Be concise but capture important details."},
                {"role": "user", "content": summary_prompt}
            ]
            
            return self._call_ollama(messages)
            
        except Exception as e:
            self.logger.error(f"Error summarizing conversation: {e}")
            return f"Conversation summary unavailable due to error: {str(e)}"
    
    def extract_user_facts(self, conversation_text: str) -> List[str]:
        """Extract key facts about the user from conversation text"""
        try:
            extraction_prompt = f"""From this conversation, extract specific, factual information about the user that should be remembered long-term. Focus on:
- Preferences (food, music, activities, etc.)
- Personal details (job, hobbies, family, etc.)
- Dislikes or things to avoid
- Goals or aspirations
- Important dates or events

Return only the facts as a simple list, one fact per line. If no significant facts are found, return "No new facts extracted."

Conversation:
{conversation_text}

Facts:"""

            messages = [
                {"role": "system", "content": "You extract key facts about users from conversations. Be specific and factual."},
                {"role": "user", "content": extraction_prompt}
            ]
            
            response = self._call_ollama(messages)
            
            # Parse the response into a list
            if "No new facts extracted" in response:
                return []
            
            facts = [fact.strip() for fact in response.split('\n') if fact.strip() and not fact.strip().startswith('-')]
            return facts
            
        except Exception as e:
            self.logger.error(f"Error extracting user facts: {e}")
            return []
    
    def clear_conversation_context(self) -> None:
        """Clear the current conversation context"""
        self.conversation_context = []
        self.logger.info("Conversation context cleared")
    
    def get_conversation_length(self) -> int:
        """Get the number of messages in current conversation context"""
        return len(self.conversation_context)
    
    def check_ollama_connection(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False