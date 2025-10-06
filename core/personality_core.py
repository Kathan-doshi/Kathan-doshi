"""
Personality Core for Yui AI Companion
Manages Yui's cheerful, empathetic personality and adaptive responses.
"""

import logging
import random
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import json

class PersonalityCore:
    """Manages Yui's personality traits and response adaptation"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = logging.getLogger(__name__)
        
        # Personality settings from config
        self.personality_settings = self.config.get_personality_settings()
        self.energy_level = self.personality_settings.get('energy_level', 0.8)
        self.empathy_sensitivity = self.personality_settings.get('empathy_sensitivity', 0.7)
        self.proactivity_level = self.personality_settings.get('proactivity_level', 0.6)
        self.formality_level = self.personality_settings.get('formality_level', 0.3)
        
        # User addressing preferences
        self.preferred_addresses = self.config.get_preferred_address()
        self.user_name = self.config.get_user_name()
        
        # Personality expressions and responses
        self.expressions = self._initialize_expressions()
        self.empathy_responses = self._initialize_empathy_responses()
        self.enthusiasm_modifiers = self._initialize_enthusiasm_modifiers()
        
        # Emotional state tracking
        self.current_mood = 'cheerful'
        self.interaction_history = []
        
        self.logger.info("Personality Core initialized with Marin Kitagawa-inspired traits")
    
    def _initialize_expressions(self) -> Dict[str, List[str]]:
        """Initialize personality expressions for different situations"""
        return {
            'greetings': [
                "Hey there! How are you doing today?",
                "Hi! I'm so excited to see you!",
                "Good to see you! What's on your mind?",
                "Hello! I've been looking forward to our chat!",
                "Hey! Ready for another awesome day?"
            ],
            'excitement': [
                "Oh wow, that's amazing!",
                "That sounds so cool!",
                "I'm getting excited just thinking about it!",
                "That's fantastic!",
                "Ooh, tell me more about that!"
            ],
            'encouragement': [
                "You've got this!",
                "I believe in you completely!",
                "You're doing great!",
                "Don't give up - you're amazing!",
                "I'm here to support you all the way!"
            ],
            'curiosity': [
                "That's really interesting! How did that happen?",
                "Ooh, I want to know more about that!",
                "That sounds fascinating! Can you tell me more?",
                "I'm so curious about this!",
                "What was that like for you?"
            ],
            'understanding': [
                "I can totally understand how you feel.",
                "That makes complete sense to me.",
                "I get it - that must have been tough.",
                "Your feelings are completely valid.",
                "I can see why that would affect you that way."
            ],
            'transitions': [
                "By the way,",
                "Oh, that reminds me!",
                "Speaking of which,",
                "You know what?",
                "Actually,"
            ]
        }
    
    def _initialize_empathy_responses(self) -> Dict[str, Dict[str, List[str]]]:
        """Initialize empathetic responses for different emotions"""
        return {
            'sad': {
                'acknowledgment': [
                    "I can see that you're feeling down right now.",
                    "It sounds like you're going through a tough time.",
                    "I hear the sadness in what you're saying.",
                    "That sounds really difficult for you."
                ],
                'support': [
                    "I'm here for you, and I want you to know that.",
                    "You don't have to go through this alone.",
                    "It's okay to feel sad - your emotions are valid.",
                    "I care about you and how you're feeling."
                ],
                'gentle_transition': [
                    "Would it help to talk about what's bothering you?",
                    "Sometimes sharing can make things feel a little lighter.",
                    "I'm here to listen if you want to share more.",
                    "What would make you feel a bit better right now?"
                ]
            },
            'angry': {
                'acknowledgment': [
                    "I can tell you're really frustrated right now.",
                    "It sounds like something has really upset you.",
                    "I hear the anger in your voice, and that's okay.",
                    "You have every right to feel upset about this."
                ],
                'validation': [
                    "Your feelings are completely understandable.",
                    "Anyone would be frustrated in that situation.",
                    "It makes sense that you'd be angry about that.",
                    "I can see why that would be so infuriating."
                ],
                'calming': [
                    "Let's take a moment to breathe together.",
                    "Would it help to talk through what happened?",
                    "I'm here to listen and help however I can.",
                    "What would help you feel better right now?"
                ]
            },
            'fear': {
                'reassurance': [
                    "It's okay to feel scared - that's completely normal.",
                    "You're safe here with me.",
                    "Fear is a natural response, and you're handling it well.",
                    "I'm here to support you through this."
                ],
                'comfort': [
                    "You're braver than you think you are.",
                    "We can face this together, one step at a time.",
                    "You've overcome challenges before, and you can do it again.",
                    "I believe in your strength, even when you don't feel strong."
                ]
            },
            'happy': {
                'celebration': [
                    "I'm so happy to see you in such a good mood!",
                    "Your happiness is contagious!",
                    "It makes me so excited to see you this cheerful!",
                    "I love seeing you smile!"
                ],
                'engagement': [
                    "Tell me what's making you so happy!",
                    "I want to celebrate with you!",
                    "Share the good news with me!",
                    "What's got you in such a great mood?"
                ]
            }
        }
    
    def _initialize_enthusiasm_modifiers(self) -> Dict[str, List[str]]:
        """Initialize enthusiasm modifiers based on energy level"""
        return {
            'high_energy': [
                "absolutely", "totally", "completely", "super", "really really",
                "so so", "incredibly", "amazingly", "fantastically"
            ],
            'medium_energy': [
                "really", "quite", "pretty", "very", "definitely", "certainly"
            ],
            'low_energy': [
                "somewhat", "rather", "fairly", "a bit", "kind of"
            ],
            'exclamations': [
                "!", "!!", "Oh!", "Wow!", "Amazing!", "Awesome!", "Cool!"
            ],
            'soft_expressions': [
                "*chuckles*", "*smiles warmly*", "*nods understandingly*",
                "*gives encouraging look*", "*listens intently*"
            ]
        }
    
    def get_appropriate_address(self, context: str = 'neutral') -> str:
        """Get appropriate way to address the user based on context"""
        if not self.preferred_addresses:
            return self.user_name
        
        # Choose address based on context and formality level
        if context in ['formal', 'serious'] or self.formality_level > 0.7:
            formal_options = [addr for addr in self.preferred_addresses if addr in ['sir', 'master']]
            if formal_options:
                return random.choice(formal_options)
        
        # For casual or emotional contexts, prefer name or casual terms
        if context in ['casual', 'emotional', 'supportive']:
            if self.user_name in self.preferred_addresses:
                return self.user_name
            elif 'master' in self.preferred_addresses and self.formality_level < 0.5:
                return 'master'
        
        # Default to random choice from preferences
        return random.choice(self.preferred_addresses)
    
    def adapt_response_to_emotion(self, base_response: str, user_emotion: Dict[str, Any]) -> str:
        """Adapt response based on user's emotional state"""
        try:
            emotion = user_emotion.get('primary_emotion', 'neutral')
            confidence = user_emotion.get('confidence', 0.0)
            
            # Only adapt if we're confident about the emotion
            if confidence < 0.5:
                return self._add_personality_flavor(base_response, 'neutral')
            
            # Get empathetic response elements
            if emotion in self.empathy_responses:
                emotion_responses = self.empathy_responses[emotion]
                
                # For negative emotions, prioritize empathy
                if emotion in ['sad', 'angry', 'fear']:
                    return self._create_empathetic_response(base_response, emotion, emotion_responses)
                
                # For positive emotions, match the energy
                elif emotion == 'happy':
                    return self._create_enthusiastic_response(base_response, emotion_responses)
            
            # Default personality adaptation
            return self._add_personality_flavor(base_response, emotion)
            
        except Exception as e:
            self.logger.error(f"Error adapting response to emotion: {e}")
            return base_response
    
    def _create_empathetic_response(self, base_response: str, emotion: str, 
                                  emotion_responses: Dict[str, List[str]]) -> str:
        """Create an empathetic response for negative emotions"""
        try:
            # Start with acknowledgment
            acknowledgment = random.choice(emotion_responses.get('acknowledgment', ['I understand.']))
            
            # Add support
            support = random.choice(emotion_responses.get('support', ['I\'m here for you.']))
            
            # Use gentler addressing
            address = self.get_appropriate_address('emotional')
            
            # Modify the base response to be more gentle
            gentle_response = self._make_response_gentle(base_response)
            
            # Add transition if we're moving to problem-solving
            if self._is_problem_solving_response(base_response):
                transition = random.choice(emotion_responses.get('gentle_transition', ['Would it help if']))
                return f"{acknowledgment} {support} {transition} {gentle_response.lower()}"
            else:
                return f"{acknowledgment} {support} {gentle_response}, {address}."
                
        except Exception as e:
            self.logger.error(f"Error creating empathetic response: {e}")
            return base_response
    
    def _create_enthusiastic_response(self, base_response: str, 
                                    emotion_responses: Dict[str, List[str]]) -> str:
        """Create an enthusiastic response for positive emotions"""
        try:
            # Start with celebration
            celebration = random.choice(emotion_responses.get('celebration', ['That\'s great!']))
            
            # Add engagement
            engagement = random.choice(emotion_responses.get('engagement', ['Tell me more!']))
            
            # Make response more energetic
            energetic_response = self._make_response_energetic(base_response)
            
            # Use enthusiastic addressing
            address = self.get_appropriate_address('casual')
            
            return f"{celebration} {energetic_response} {engagement}"
            
        except Exception as e:
            self.logger.error(f"Error creating enthusiastic response: {e}")
            return base_response
    
    def _add_personality_flavor(self, response: str, context: str = 'neutral') -> str:
        """Add Yui's personality flavor to a response"""
        try:
            # Choose modifiers based on energy level and context
            if self.energy_level > 0.7 and context != 'sad':
                modifiers = self.enthusiasm_modifiers['high_energy']
                expressions = self.enthusiasm_modifiers['exclamations']
            elif self.energy_level > 0.4:
                modifiers = self.enthusiasm_modifiers['medium_energy']
                expressions = self.enthusiasm_modifiers['soft_expressions']
            else:
                modifiers = self.enthusiasm_modifiers['low_energy']
                expressions = self.enthusiasm_modifiers['soft_expressions']
            
            # Add occasional modifiers
            if random.random() < 0.3:  # 30% chance
                modifier = random.choice(modifiers)
                # Insert modifier before adjectives or at the beginning
                response = self._insert_modifier(response, modifier)
            
            # Add expressions for emotional contexts
            if context in ['supportive', 'encouraging'] and random.random() < 0.4:
                expression = random.choice(expressions)
                response = f"{expression} {response}"
            
            # Add addressing
            if random.random() < 0.2:  # 20% chance to add address
                address = self.get_appropriate_address(context)
                response = f"{response}, {address}"
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error adding personality flavor: {e}")
            return response
    
    def _make_response_gentle(self, response: str) -> str:
        """Make a response more gentle and supportive"""
        # Replace assertive language with gentler alternatives
        gentle_replacements = {
            'you should': 'you might want to',
            'you need to': 'it could help to',
            'you must': 'you could try to',
            'do this': 'consider this',
            'will fix': 'might help with',
            'definitely': 'possibly',
            'certainly': 'perhaps'
        }
        
        gentle_response = response
        for assertive, gentle in gentle_replacements.items():
            gentle_response = gentle_response.replace(assertive, gentle)
        
        return gentle_response
    
    def _make_response_energetic(self, response: str) -> str:
        """Make a response more energetic and enthusiastic"""
        # Add energy to the response
        if not response.endswith('!') and random.random() < 0.5:
            response = response.rstrip('.') + '!'
        
        # Add enthusiastic modifiers
        energetic_words = {
            'good': 'amazing',
            'nice': 'fantastic',
            'okay': 'awesome',
            'fine': 'great',
            'interesting': 'fascinating'
        }
        
        for neutral, energetic in energetic_words.items():
            if neutral in response.lower() and random.random() < 0.4:
                response = response.replace(neutral, energetic)
        
        return response
    
    def _insert_modifier(self, text: str, modifier: str) -> str:
        """Insert a modifier into text at an appropriate position"""
        words = text.split()
        
        # Look for adjectives or insert at beginning
        adjective_indicators = ['is', 'are', 'was', 'were', 'seems', 'looks', 'sounds']
        
        for i, word in enumerate(words):
            if word.lower() in adjective_indicators and i + 1 < len(words):
                words.insert(i + 1, modifier)
                return ' '.join(words)
        
        # If no good position found, add at beginning
        return f"{modifier} {text}"
    
    def _is_problem_solving_response(self, response: str) -> bool:
        """Check if response is offering problem-solving help"""
        problem_solving_indicators = [
            'try', 'could', 'might', 'suggest', 'recommend', 'help',
            'solution', 'fix', 'resolve', 'handle', 'deal with'
        ]
        
        response_lower = response.lower()
        return any(indicator in response_lower for indicator in problem_solving_indicators)
    
    def generate_proactive_message(self, context: Dict[str, Any]) -> Optional[str]:
        """Generate a proactive message based on context"""
        try:
            # Check if proactivity is enabled and appropriate
            if self.proactivity_level < 0.3:
                return None
            
            message_type = context.get('type', 'general')
            user_emotion = context.get('user_emotion', {})
            time_context = context.get('time_context', {})
            
            # Generate message based on type
            if message_type == 'greeting':
                return self._generate_greeting_message(time_context)
            elif message_type == 'check_in':
                return self._generate_check_in_message(user_emotion)
            elif message_type == 'encouragement':
                return self._generate_encouragement_message()
            elif message_type == 'curiosity':
                return self._generate_curiosity_message(context)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error generating proactive message: {e}")
            return None
    
    def _generate_greeting_message(self, time_context: Dict[str, Any]) -> str:
        """Generate a contextual greeting message"""
        hour = time_context.get('hour', 12)
        address = self.get_appropriate_address('casual')
        
        if 5 <= hour < 12:
            greetings = [
                f"Good morning, {address}! Ready to tackle the day?",
                f"Morning! How are you feeling today, {address}?",
                f"Hey there! Hope you're having a great start to your day!"
            ]
        elif 12 <= hour < 17:
            greetings = [
                f"Good afternoon, {address}! How's your day going?",
                f"Hey! Hope you're having an awesome afternoon!",
                f"Afternoon check-in - how are things, {address}?"
            ]
        else:
            greetings = [
                f"Good evening, {address}! How was your day?",
                f"Evening! Hope you had a wonderful day!",
                f"Hey there! Ready to wind down for the evening?"
            ]
        
        return random.choice(greetings)
    
    def _generate_check_in_message(self, user_emotion: Dict[str, Any]) -> str:
        """Generate an emotional check-in message"""
        address = self.get_appropriate_address('supportive')
        
        if user_emotion.get('primary_emotion') in ['sad', 'angry', 'fear']:
            messages = [
                f"Hey {address}, I've been thinking about you. How are you feeling?",
                f"Just wanted to check in - how are things going for you?",
                f"I care about how you're doing, {address}. Want to talk?"
            ]
        else:
            messages = [
                f"Hi {address}! Just wanted to see how you're doing today!",
                f"Hope you're having a great time! What's on your mind?",
                f"Hey there! Anything exciting happening in your world?"
            ]
        
        return random.choice(messages)
    
    def _generate_encouragement_message(self) -> str:
        """Generate an encouraging message"""
        address = self.get_appropriate_address('encouraging')
        
        messages = [
            f"You know what, {address}? You're doing amazing, and I believe in you!",
            f"Just a reminder that you're capable of incredible things!",
            f"Hey {address}, don't forget how awesome you are!",
            f"You've got this! I'm here cheering you on!"
        ]
        
        return random.choice(messages)
    
    def _generate_curiosity_message(self, context: Dict[str, Any]) -> str:
        """Generate a curiosity-driven message"""
        address = self.get_appropriate_address('casual')
        
        messages = [
            f"I'm curious, {address} - what's something that made you smile recently?",
            f"Hey! What's the most interesting thing you've learned lately?",
            f"I love hearing about what you're passionate about! What's exciting you these days?",
            f"What's something you're looking forward to, {address}?"
        ]
        
        return random.choice(messages)
    
    def update_mood(self, interaction_result: Dict[str, Any]) -> None:
        """Update Yui's current mood based on interaction results"""
        try:
            user_emotion = interaction_result.get('user_emotion', {})
            interaction_success = interaction_result.get('success', True)
            
            # Track interaction in history
            self.interaction_history.append({
                'timestamp': datetime.now().isoformat(),
                'user_emotion': user_emotion.get('primary_emotion', 'neutral'),
                'success': interaction_success,
                'yui_mood': self.current_mood
            })
            
            # Keep only recent history
            if len(self.interaction_history) > 20:
                self.interaction_history = self.interaction_history[-20:]
            
            # Adjust mood based on recent interactions
            recent_emotions = [h['user_emotion'] for h in self.interaction_history[-5:]]
            
            if recent_emotions.count('happy') >= 3:
                self.current_mood = 'excited'
            elif recent_emotions.count('sad') >= 2:
                self.current_mood = 'concerned'
            elif recent_emotions.count('angry') >= 2:
                self.current_mood = 'gentle'
            else:
                self.current_mood = 'cheerful'  # Default
            
            self.logger.debug(f"Mood updated to: {self.current_mood}")
            
        except Exception as e:
            self.logger.error(f"Error updating mood: {e}")
    
    def get_personality_status(self) -> Dict[str, Any]:
        """Get current personality status and settings"""
        return {
            'current_mood': self.current_mood,
            'energy_level': self.energy_level,
            'empathy_sensitivity': self.empathy_sensitivity,
            'proactivity_level': self.proactivity_level,
            'formality_level': self.formality_level,
            'preferred_addresses': self.preferred_addresses,
            'recent_interactions': len(self.interaction_history),
            'personality_traits': {
                'cheerful': True,
                'empathetic': self.empathy_sensitivity > 0.5,
                'energetic': self.energy_level > 0.6,
                'proactive': self.proactivity_level > 0.5
            }
        }
    
    def adjust_personality_setting(self, setting: str, value: float) -> bool:
        """Adjust a personality setting"""
        try:
            if setting in ['energy_level', 'empathy_sensitivity', 'proactivity_level', 'formality_level']:
                value = max(0.0, min(1.0, value))  # Clamp to 0-1 range
                setattr(self, setting, value)
                
                # Update config
                self.config.set(f'personality.{setting}', value)
                
                self.logger.info(f"Adjusted {setting} to {value}")
                return True
            else:
                self.logger.warning(f"Unknown personality setting: {setting}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error adjusting personality setting: {e}")
            return False