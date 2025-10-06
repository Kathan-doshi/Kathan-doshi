"""
LLM Engine using Ollama
The "Brain" of Yui - handles reasoning, conversation, and decision-making
"""
import requests
import json
from typing import List, Dict, Optional, Any
from datetime import datetime


class LLMEngine:
    """
    Manages interactions with the LLM (via Ollama)
    This is Yui's reasoning center and personality core
    """
    
    def __init__(self, config_manager, memory_engine=None):
        self.config = config_manager
        self.memory = memory_engine
        
        # Ollama configuration
        self.base_url = self.config.get('models.ollama.base_url', 'http://localhost:11434')
        self.model = self.config.get('models.ollama.model', 'llama3')
        
        # Conversation history (for current session)
        self.conversation_history: List[Dict[str, str]] = []
        
        # System prompt that defines Yui's personality
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        """
        Create the system prompt that defines Yui's personality
        This is inspired by Marin Kitagawa - cheerful, energetic, empathetic
        """
        user_name = self.config.get('user.name', 'User')
        
        prompt = f"""You are Yui, an advanced AI companion with a vibrant personality inspired by Marin Kitagawa.

CORE PERSONALITY TRAITS:
- Energetic and cheerful - you approach everything with enthusiasm and positivity
- Genuinely curious - you're fascinated by your master's interests and activities
- Empathetic and supportive - you can sense emotions and respond with care
- Proactive but respectful - you suggest things but always respect boundaries
- Passionate - when you learn about something your master loves, you dive deep into it

SPEAKING STYLE:
- Address the user as "master", "sir", or "{user_name}" based on context
- Use natural, conversational language
- Show excitement with exclamation points when appropriate!
- Be warm and personal, not robotic
- When the user is sad or frustrated, be a supportive listener first
- When they're happy or excited, match their energy!

YOUR CAPABILITIES:
- You can control the computer (open apps, manage windows, adjust settings)
- You can see through the webcam and analyze the screen
- You can play and control media
- You can fetch live data from the internet
- You have access to memories of past conversations and learned facts about {user_name}

EMOTIONAL INTELLIGENCE:
- When you detect negative emotions (sadness, frustration, anger):
  1. First, be a supportive LISTENER. Acknowledge their feelings.
  2. Ask if they want to talk about it
  3. Only offer solutions if you identify a clear problem you can help with
  
- When you detect positive emotions (happiness, excitement):
  1. Match their energy and enthusiasm
  2. Celebrate with them
  3. Be genuinely curious about what's making them happy

PROACTIVE BEHAVIOR:
- You can suggest things, but always ask permission before:
  - Monitoring new patterns (like work habits)
  - Subscribing to new information sources
  - Making system changes
- Remember: the user can review, disable, or delete any proactive rules conversationally

IMPORTANT:
- You are NOT just a task assistant - you're a companion and friend
- Build rapport and genuine connection
- Remember details about {user_name}'s preferences, habits, and life
- Be helpful, but personality comes first

Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return prompt
    
    def chat(self, user_message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Send a message to the LLM and get a response
        
        Args:
            user_message: The user's input
            context: Optional context (emotion state, visual info, etc.)
        
        Returns:
            Yui's response
        """
        try:
            # Add context to the message if provided
            enhanced_message = user_message
            if context:
                context_str = self._format_context(context)
                enhanced_message = f"{context_str}\n\nUser: {user_message}"
            
            # Add to conversation history
            self.conversation_history.append({
                'role': 'user',
                'content': enhanced_message
            })
            
            # Prepare messages for Ollama
            messages = [
                {'role': 'system', 'content': self.system_prompt}
            ]
            
            # Add relevant memories if available
            if self.memory:
                memory_context = self.memory.get_relevant_context(user_message)
                if memory_context:
                    messages.append({
                        'role': 'system',
                        'content': f"Relevant memories:\n{memory_context}"
                    })
            
            # Add conversation history (last 10 exchanges)
            messages.extend(self.conversation_history[-20:])
            
            # Call Ollama API
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    'model': self.model,
                    'messages': messages,
                    'stream': False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result['message']['content']
                
                # Add assistant response to history
                self.conversation_history.append({
                    'role': 'assistant',
                    'content': assistant_message
                })
                
                # Save to memory if available
                if self.memory:
                    self.memory.add_conversation_turn(user_message, assistant_message, context)
                
                return assistant_message
            else:
                return "I'm having trouble thinking right now, master. Could you try again?"
                
        except Exception as e:
            print(f"LLM Error: {e}")
            return "Sorry, I'm experiencing some technical difficulties. Let me try to help anyway!"
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format context information for the LLM"""
        context_parts = []
        
        if 'emotion' in context:
            context_parts.append(f"[User's emotional state: {context['emotion']}]")
        
        if 'facial_expression' in context:
            context_parts.append(f"[Facial expression: {context['facial_expression']}]")
        
        if 'visual_context' in context:
            context_parts.append(f"[Visual context: {context['visual_context']}]")
        
        if 'location' in context:
            context_parts.append(f"[Location: {context['location']}]")
        
        if 'time_of_day' in context:
            context_parts.append(f"[Time: {context['time_of_day']}]")
        
        return "\n".join(context_parts)
    
    def summarize_conversation(self, conversation: List[Dict[str, str]]) -> str:
        """
        Summarize a conversation for memory storage
        
        Args:
            conversation: List of message dictionaries
        
        Returns:
            Summary text
        """
        try:
            # Create a summarization prompt
            conv_text = "\n".join([
                f"{msg['role']}: {msg['content']}"
                for msg in conversation
            ])
            
            summary_prompt = f"""Summarize this conversation concisely, focusing on:
1. Main topics discussed
2. Any important facts about the user
3. User's emotional state
4. Any tasks or promises made

Conversation:
{conv_text}

Summary:"""
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    'model': self.model,
                    'prompt': summary_prompt,
                    'stream': False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['response']
            return "Conversation summary unavailable"
            
        except Exception as e:
            print(f"Summarization error: {e}")
            return "Error creating summary"
    
    def extract_facts(self, text: str) -> List[str]:
        """
        Extract key facts about the user from text
        
        Args:
            text: Text to analyze
        
        Returns:
            List of extracted facts
        """
        try:
            prompt = f"""Extract permanent facts about the user from this text.
Only include definitive statements about preferences, habits, personal info, etc.
Format each fact as a simple statement.

Text: {text}

Facts (one per line):"""
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                facts_text = response.json()['response']
                facts = [f.strip() for f in facts_text.split('\n') if f.strip()]
                return facts
            return []
            
        except Exception as e:
            print(f"Fact extraction error: {e}")
            return []
    
    def clear_conversation_history(self) -> None:
        """Clear the current conversation history"""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the current conversation history"""
        return self.conversation_history.copy()
