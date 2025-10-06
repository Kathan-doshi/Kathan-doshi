"""
Web Skills Module
Fetches live data from the internet (weather, news, etc.)
"""
import requests
from typing import Optional, Dict, List
from datetime import datetime


class WebSkills:
    """
    Web integration skills for fetching live data
    Ensures Yui has access to current information, not outdated LLM knowledge
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.location = self.config.get('user.location', 'Ahmedabad, India')
        
        # API Keys
        self.weather_api_key = self.config.get('api_keys.openweathermap')
    
    # === Weather & Environmental Data ===
    
    def get_weather(self) -> Optional[Dict]:
        """
        Get current weather for user's location
        Uses OpenWeatherMap API
        """
        if not self.weather_api_key or self.weather_api_key == "YOUR_API_KEY_HERE":
            return self._get_weather_fallback()
        
        try:
            # Get coordinates for location
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct"
            geo_params = {
                'q': self.location,
                'limit': 1,
                'appid': self.weather_api_key
            }
            
            geo_response = requests.get(geo_url, params=geo_params, timeout=10)
            
            if geo_response.status_code != 200:
                return None
            
            geo_data = geo_response.json()
            if not geo_data:
                return None
            
            lat = geo_data[0]['lat']
            lon = geo_data[0]['lon']
            
            # Get weather data
            weather_url = "https://api.openweathermap.org/data/2.5/weather"
            weather_params = {
                'lat': lat,
                'lon': lon,
                'appid': self.weather_api_key,
                'units': 'metric'
            }
            
            weather_response = requests.get(weather_url, params=weather_params, timeout=10)
            
            if weather_response.status_code == 200:
                data = weather_response.json()
                
                return {
                    'location': self.location,
                    'temperature': data['main']['temp'],
                    'feels_like': data['main']['feels_like'],
                    'humidity': data['main']['humidity'],
                    'description': data['weather'][0]['description'],
                    'wind_speed': data['wind']['speed'],
                    'timestamp': datetime.now().isoformat()
                }
            
            return None
        except Exception as e:
            print(f"Error fetching weather: {e}")
            return None
    
    def _get_weather_fallback(self) -> Dict:
        """Fallback weather info when API key is not configured"""
        return {
            'location': self.location,
            'message': 'Weather API not configured. Please add OpenWeatherMap API key to config.json',
            'timestamp': datetime.now().isoformat()
        }
    
    def get_air_quality(self) -> Optional[Dict]:
        """
        Get air quality data for user's location
        Uses OpenWeatherMap Air Pollution API
        """
        if not self.weather_api_key or self.weather_api_key == "YOUR_API_KEY_HERE":
            return None
        
        try:
            # Get coordinates for location
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct"
            geo_params = {
                'q': self.location,
                'limit': 1,
                'appid': self.weather_api_key
            }
            
            geo_response = requests.get(geo_url, params=geo_params, timeout=10)
            
            if geo_response.status_code != 200:
                return None
            
            geo_data = geo_response.json()
            if not geo_data:
                return None
            
            lat = geo_data[0]['lat']
            lon = geo_data[0]['lon']
            
            # Get air quality data
            air_url = "http://api.openweathermap.org/data/2.5/air_pollution"
            air_params = {
                'lat': lat,
                'lon': lon,
                'appid': self.weather_api_key
            }
            
            air_response = requests.get(air_url, params=air_params, timeout=10)
            
            if air_response.status_code == 200:
                data = air_response.json()
                
                aqi = data['list'][0]['main']['aqi']
                components = data['list'][0]['components']
                
                # AQI levels: 1=Good, 2=Fair, 3=Moderate, 4=Poor, 5=Very Poor
                aqi_labels = {
                    1: 'Good',
                    2: 'Fair',
                    3: 'Moderate',
                    4: 'Poor',
                    5: 'Very Poor'
                }
                
                return {
                    'location': self.location,
                    'aqi': aqi,
                    'aqi_label': aqi_labels.get(aqi, 'Unknown'),
                    'pm2_5': components.get('pm2_5'),
                    'pm10': components.get('pm10'),
                    'co': components.get('co'),
                    'no2': components.get('no2'),
                    'o3': components.get('o3'),
                    'timestamp': datetime.now().isoformat()
                }
            
            return None
        except Exception as e:
            print(f"Error fetching air quality: {e}")
            return None
    
    def get_forecast(self, days: int = 5) -> Optional[List[Dict]]:
        """
        Get weather forecast
        
        Args:
            days: Number of days to forecast (max 5)
        
        Returns:
            List of daily forecasts
        """
        if not self.weather_api_key or self.weather_api_key == "YOUR_API_KEY_HERE":
            return None
        
        try:
            # Get coordinates for location
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct"
            geo_params = {
                'q': self.location,
                'limit': 1,
                'appid': self.weather_api_key
            }
            
            geo_response = requests.get(geo_url, params=geo_params, timeout=10)
            
            if geo_response.status_code != 200:
                return None
            
            geo_data = geo_response.json()
            if not geo_data:
                return None
            
            lat = geo_data[0]['lat']
            lon = geo_data[0]['lon']
            
            # Get forecast data
            forecast_url = "https://api.openweathermap.org/data/2.5/forecast"
            forecast_params = {
                'lat': lat,
                'lon': lon,
                'appid': self.weather_api_key,
                'units': 'metric',
                'cnt': days * 8  # 8 forecasts per day (3-hour intervals)
            }
            
            forecast_response = requests.get(forecast_url, params=forecast_params, timeout=10)
            
            if forecast_response.status_code == 200:
                data = forecast_response.json()
                
                # Group by day
                daily_forecasts = {}
                for item in data['list']:
                    date = item['dt_txt'].split()[0]
                    if date not in daily_forecasts:
                        daily_forecasts[date] = {
                            'date': date,
                            'temps': [],
                            'descriptions': [],
                            'humidity': []
                        }
                    
                    daily_forecasts[date]['temps'].append(item['main']['temp'])
                    daily_forecasts[date]['descriptions'].append(item['weather'][0]['description'])
                    daily_forecasts[date]['humidity'].append(item['main']['humidity'])
                
                # Summarize each day
                result = []
                for date, data in list(daily_forecasts.items())[:days]:
                    result.append({
                        'date': date,
                        'temp_min': min(data['temps']),
                        'temp_max': max(data['temps']),
                        'temp_avg': sum(data['temps']) / len(data['temps']),
                        'description': max(set(data['descriptions']), key=data['descriptions'].count),
                        'humidity_avg': sum(data['humidity']) / len(data['humidity'])
                    })
                
                return result
            
            return None
        except Exception as e:
            print(f"Error fetching forecast: {e}")
            return None
    
    # === Web Search & Information ===
    
    def search_web(self, query: str) -> Optional[str]:
        """
        Perform a web search and return summary
        This is a placeholder - in production, use DuckDuckGo API or similar
        """
        # For now, return a message about the search
        return f"Web search for '{query}' - Integration pending"
    
    def get_current_time(self) -> Dict[str, str]:
        """Get current time and date"""
        now = datetime.now()
        return {
            'date': now.strftime('%Y-%m-%d'),
            'time': now.strftime('%H:%M:%S'),
            'day_of_week': now.strftime('%A'),
            'timestamp': now.isoformat()
        }
    
    # === News & Updates ===
    
    def get_news_headlines(self, category: str = 'general', country: str = 'in') -> List[Dict]:
        """
        Get news headlines
        This is a placeholder - in production, integrate with NewsAPI or similar
        
        Args:
            category: news category (general, business, tech, sports, etc.)
            country: country code (in for India)
        
        Returns:
            List of news articles
        """
        # Placeholder response
        return [{
            'title': 'News API Integration Pending',
            'description': 'Please configure a news API in the config to get live news',
            'source': 'Yui',
            'timestamp': datetime.now().isoformat()
        }]
    
    # === Utility Functions ===
    
    def is_internet_connected(self) -> bool:
        """Check if internet connection is available"""
        try:
            requests.get('https://www.google.com', timeout=5)
            return True
        except Exception:
            return False
    
    def get_public_ip(self) -> Optional[str]:
        """Get public IP address"""
        try:
            response = requests.get('https://api.ipify.org?format=json', timeout=5)
            if response.status_code == 200:
                return response.json()['ip']
            return None
        except Exception as e:
            print(f"Error getting public IP: {e}")
            return None
