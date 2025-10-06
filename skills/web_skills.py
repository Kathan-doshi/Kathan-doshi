"""
Web Skills for Yui AI Companion
Handles web searches, weather information, and online data retrieval.
"""

import requests
import json
import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import webbrowser

from .skill_manager import BaseSkill

class WebSkill(BaseSkill):
    """Handles web-based operations and information retrieval"""
    
    def __init__(self, config_manager):
        super().__init__(config_manager)
        
        # API keys
        self.weather_api_key = self.config.get('api_keys.openweather_api_key')
        
        # User location for weather
        self.user_location = self.config.get('user.location', 'Ahmedabad, India')
        
        # Web search patterns
        self.search_patterns = [
            r'search\s+(?:for\s+)?(.+)',
            r'look\s+up\s+(.+)',
            r'find\s+(?:information\s+about\s+)?(.+)',
            r'google\s+(.+)',
            r'what\s+is\s+(.+)',
            r'who\s+is\s+(.+)',
            r'how\s+(?:to\s+)?(.+)',
            r'where\s+is\s+(.+)',
            r'when\s+(?:is\s+)?(.+)'
        ]
        
        # Weather patterns
        self.weather_patterns = [
            r'weather',
            r'temperature',
            r'how\s+(?:hot|cold|warm)\s+is\s+it',
            r'what\'s\s+the\s+weather',
            r'is\s+it\s+(?:raining|sunny|cloudy)',
            r'air\s+quality',
            r'humidity'
        ]
        
        # News patterns
        self.news_patterns = [
            r'news',
            r'latest\s+news',
            r'what\'s\s+happening',
            r'current\s+events',
            r'headlines'
        ]
        
        # Time patterns
        self.time_patterns = [
            r'what\s+time\s+is\s+it',
            r'current\s+time',
            r'what\'s\s+the\s+time',
            r'time\s+now'
        ]
    
    def get_skill_name(self) -> str:
        return "Web & Information"
    
    def get_keywords(self) -> List[str]:
        return [
            'search', 'google', 'look up', 'find', 'what is', 'who is',
            'weather', 'temperature', 'news', 'time', 'how to',
            'where is', 'when is', 'air quality', 'humidity'
        ]
    
    def can_handle(self, user_input: str) -> bool:
        """Check if this skill can handle the user input"""
        user_input_lower = user_input.lower()
        
        # Check search patterns
        for pattern in self.search_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        # Check weather patterns
        for pattern in self.weather_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        # Check news patterns
        for pattern in self.news_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        # Check time patterns
        for pattern in self.time_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        return False
    
    def execute(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute web skill command"""
        try:
            user_input_lower = user_input.lower()
            
            # Weather information
            if any(re.search(pattern, user_input_lower) for pattern in self.weather_patterns):
                return self._handle_weather_request(user_input_lower)
            
            # Time information
            elif any(re.search(pattern, user_input_lower) for pattern in self.time_patterns):
                return self._handle_time_request()
            
            # News information
            elif any(re.search(pattern, user_input_lower) for pattern in self.news_patterns):
                return self._handle_news_request(user_input_lower)
            
            # Web search
            elif any(re.search(pattern, user_input_lower) for pattern in self.search_patterns):
                return self._handle_web_search(user_input_lower)
            
            return {
                'handled': False,
                'response': "I'm not sure how to handle that web request."
            }
            
        except Exception as e:
            self.logger.error(f"Error executing web skill: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': f"I had trouble with that web request: {str(e)}"
            }
    
    def _handle_weather_request(self, user_input: str) -> Dict[str, Any]:
        """Handle weather information requests"""
        try:
            if not self.weather_api_key or self.weather_api_key == "your_openweather_api_key_here":
                return {
                    'handled': True,
                    'success': False,
                    'response': "I'd love to help with weather information, but I need an OpenWeatherMap API key to be configured first!"
                }
            
            # Get weather data
            weather_data = self._get_weather_data()
            
            if not weather_data:
                return {
                    'handled': True,
                    'success': False,
                    'response': "I'm having trouble getting weather information right now. Please try again later!"
                }
            
            # Format weather response
            response = self._format_weather_response(weather_data, user_input)
            
            return {
                'handled': True,
                'success': True,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling weather request: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble getting weather information."
            }
    
    def _get_weather_data(self) -> Optional[Dict[str, Any]]:
        """Get weather data from OpenWeatherMap API"""
        try:
            # Current weather
            current_url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': self.user_location,
                'appid': self.weather_api_key,
                'units': 'metric'
            }
            
            response = requests.get(current_url, params=params, timeout=10)
            if response.status_code == 200:
                current_weather = response.json()
                
                # Air quality data
                if 'coord' in current_weather:
                    lat = current_weather['coord']['lat']
                    lon = current_weather['coord']['lon']
                    
                    air_quality_url = f"http://api.openweathermap.org/data/2.5/air_pollution"
                    air_params = {
                        'lat': lat,
                        'lon': lon,
                        'appid': self.weather_api_key
                    }
                    
                    air_response = requests.get(air_quality_url, params=air_params, timeout=10)
                    if air_response.status_code == 200:
                        current_weather['air_quality'] = air_response.json()
                
                return current_weather
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting weather data: {e}")
            return None
    
    def _format_weather_response(self, weather_data: Dict[str, Any], user_input: str) -> str:
        """Format weather data into a natural response"""
        try:
            # Extract weather information
            temp = weather_data['main']['temp']
            feels_like = weather_data['main']['feels_like']
            humidity = weather_data['main']['humidity']
            description = weather_data['weather'][0]['description']
            city = weather_data['name']
            
            # Base weather info
            response_parts = []
            
            if 'temperature' in user_input or 'hot' in user_input or 'cold' in user_input or 'warm' in user_input:
                response_parts.append(f"The temperature in {city} is {temp}°C, feeling like {feels_like}°C.")
            
            elif 'humidity' in user_input:
                response_parts.append(f"The humidity in {city} is {humidity}%.")
            
            elif 'air quality' in user_input:
                if 'air_quality' in weather_data:
                    aqi = weather_data['air_quality']['list'][0]['main']['aqi']
                    aqi_descriptions = {
                        1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"
                    }
                    aqi_desc = aqi_descriptions.get(aqi, "Unknown")
                    response_parts.append(f"The air quality in {city} is {aqi_desc} (AQI: {aqi}).")
                else:
                    response_parts.append("I couldn't get air quality information right now.")
            
            else:
                # General weather
                response_parts.append(f"In {city}, it's currently {temp}°C with {description}.")
                response_parts.append(f"It feels like {feels_like}°C with {humidity}% humidity.")
                
                # Add air quality if available
                if 'air_quality' in weather_data:
                    aqi = weather_data['air_quality']['list'][0]['main']['aqi']
                    aqi_descriptions = {
                        1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"
                    }
                    aqi_desc = aqi_descriptions.get(aqi, "Unknown")
                    response_parts.append(f"Air quality is {aqi_desc}.")
            
            return " ".join(response_parts)
            
        except Exception as e:
            self.logger.error(f"Error formatting weather response: {e}")
            return "I got weather data but had trouble formatting it properly."
    
    def _handle_time_request(self) -> Dict[str, Any]:
        """Handle time information requests"""
        try:
            now = datetime.now()
            
            # Format time nicely
            time_str = now.strftime("%I:%M %p")
            date_str = now.strftime("%A, %B %d, %Y")
            
            response = f"It's currently {time_str} on {date_str}."
            
            return {
                'handled': True,
                'success': True,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling time request: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble getting the current time."
            }
    
    def _handle_news_request(self, user_input: str) -> Dict[str, Any]:
        """Handle news information requests"""
        try:
            # For now, provide a helpful response about news
            # This could be enhanced with a news API
            
            response = "I'd love to help you with news! For the latest updates, I recommend checking reputable news sources like BBC, Reuters, or your preferred news app. Is there a specific topic you'd like me to help you search for?"
            
            return {
                'handled': True,
                'success': True,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling news request: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble with that news request."
            }
    
    def _handle_web_search(self, user_input: str) -> Dict[str, Any]:
        """Handle web search requests"""
        try:
            # Extract search query
            query = self._extract_search_query(user_input)
            
            if not query:
                return {
                    'handled': True,
                    'success': False,
                    'response': "I couldn't understand what you want me to search for."
                }
            
            # Open web search
            search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
            
            try:
                webbrowser.open(search_url)
                response = f"I've opened a web search for '{query}' in your browser!"
                success = True
            except Exception as e:
                self.logger.error(f"Error opening browser: {e}")
                response = f"I can help you search for '{query}' - try opening your browser and searching for it!"
                success = False
            
            return {
                'handled': True,
                'success': success,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling web search: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble with that search request."
            }
    
    def _extract_search_query(self, user_input: str) -> Optional[str]:
        """Extract search query from user input"""
        try:
            # Try each search pattern
            for pattern in self.search_patterns:
                match = re.search(pattern, user_input)
                if match:
                    query = match.group(1).strip()
                    
                    # Clean up common words
                    query = re.sub(r'\s+(please|for me|about)$', '', query)
                    
                    return query if query else None
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error extracting search query: {e}")
            return None
    
    def _get_quick_answer(self, query: str) -> Optional[str]:
        """Get a quick answer for simple queries (could be enhanced with APIs)"""
        try:
            query_lower = query.lower()
            
            # Simple built-in answers
            quick_answers = {
                'what is python': 'Python is a popular programming language known for its simplicity and versatility.',
                'what is ai': 'AI (Artificial Intelligence) refers to computer systems that can perform tasks typically requiring human intelligence.',
                'what is machine learning': 'Machine Learning is a subset of AI where computers learn patterns from data without being explicitly programmed.',
                'what is the meaning of life': 'According to "The Hitchhiker\'s Guide to the Galaxy," it\'s 42! But philosophically, that\'s for you to discover.',
                'who is the president of india': 'The current President of India is Droupadi Murmu (as of 2024).',
                'what is the capital of india': 'The capital of India is New Delhi.'
            }
            
            return quick_answers.get(query_lower)
            
        except Exception as e:
            self.logger.error(f"Error getting quick answer: {e}")
            return None
    
    def can_handle_action(self, action: str) -> bool:
        """Check if this skill can handle a specific action"""
        web_actions = ['get_weather', 'web_search', 'get_time', 'get_news']
        return action in web_actions
    
    def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific action"""
        try:
            if action == 'get_weather':
                return self._handle_weather_request('weather')
            
            elif action == 'web_search':
                query = params.get('query', '')
                return self._handle_web_search(f'search {query}')
            
            elif action == 'get_time':
                return self._handle_time_request()
            
            elif action == 'get_news':
                return self._handle_news_request('news')
            
            return {'success': False, 'error': f'Unknown action: {action}'}
            
        except Exception as e:
            self.logger.error(f"Error executing action {action}: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_help_text(self) -> str:
        return """Web & Information Skill - I can help you with:

Weather Information:
- "What's the weather?" - Get current weather
- "Temperature" - Get current temperature
- "Air quality" - Check air quality
- "Humidity" - Get humidity levels

Web Search:
- "Search for [topic]" - Open web search
- "Google [query]" - Search Google
- "Look up [information]" - Find information
- "What/Who/How/Where/When is [query]" - General questions

Time & Date:
- "What time is it?" - Get current time
- "Current time" - Get time and date

News:
- "News" or "Latest news" - Get news suggestions

Note: Weather requires an OpenWeatherMap API key to be configured.
"""