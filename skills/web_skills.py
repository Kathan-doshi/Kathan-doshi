"""
Web Skills for Yui AI Companion

Provides web interaction capabilities including browsing, searching,
live data retrieval, and content summarization.
"""

import asyncio
import json
import logging
import os
import re
import time
from typing import Dict, List, Optional, Any, Tuple

import requests
from bs4 import BeautifulSoup

class WebSkills:
    """
    Web Skills for internet interaction and data retrieval

    Handles web browsing, searching, live data APIs, and content processing.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Web_Skills")

        # Web skills settings
        self.enabled = config["skills"]["web_skills"]["enabled"]
        self.search_provider = config["skills"]["web_skills"]["search_provider"]

        # API configurations
        self.weather_api_key = config["apis"]["openweathermap"]["api_key"]
        self.weather_base_url = config["apis"]["openweathermap"]["base_url"]

        # Request settings
        self.timeout = 10
        self.max_retries = 3

        # Cache for API responses
        self.cache = {}
        self.cache_expiry = 300  # 5 minutes

    def search_web(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search the web for information

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of search results
        """
        try:
            if self.search_provider == "google":
                return self._search_google(query, num_results)
            else:
                # Default to DuckDuckGo if other provider not supported
                return self._search_duckduckgo(query, num_results)

        except Exception as e:
            self.logger.error(f"Error searching web: {e}")
            return []

    def _search_google(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search using Google (via scraping)"""
        try:
            # Note: This is a simplified implementation
            # In production, you'd want to use the Google Custom Search API
            # or a proper search service

            results = []
            # Placeholder for actual Google search implementation
            # This would typically use requests to scrape search results

            return results

        except Exception as e:
            self.logger.error(f"Error searching Google: {e}")
            return []

    def _search_duckduckgo(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo"""
        try:
            url = "https://duckduckgo.com/html/"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            params = {
                'q': query,
                's': '0'
            }

            response = requests.get(url, params=params, headers=headers, timeout=self.timeout)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []

                # Parse DuckDuckGo results
                for result in soup.find_all('div', class_='result')[:num_results]:
                    title_elem = result.find('a', class_='result__a')
                    snippet_elem = result.find('a', class_='result__snippet')

                    if title_elem and snippet_elem:
                        results.append({
                            'title': title_elem.get_text(),
                            'url': title_elem['href'],
                            'snippet': snippet_elem.get_text(),
                            'source': 'duckduckgo'
                        })

                return results

            return []

        except Exception as e:
            self.logger.error(f"Error searching DuckDuckGo: {e}")
            return []

    def get_weather(self, city: str = None) -> Optional[Dict[str, Any]]:
        """
        Get current weather information

        Args:
            city: City name (uses config default if None)

        Returns:
            Weather data dictionary or None if failed
        """
        try:
            if not self.weather_api_key or self.weather_api_key == "YOUR_OPENWEATHERMAP_API_KEY":
                self.logger.warning("Weather API key not configured")
                return self._get_mock_weather()

            city = city or self.config["user"]["location"]["city"]

            # Check cache first
            cache_key = f"weather_{city}"
            cached_data = self._get_cached_data(cache_key)
            if cached_data:
                return cached_data

            # Make API request
            url = f"{self.weather_base_url}/weather"
            params = {
                'q': city,
                'appid': self.weather_api_key,
                'units': 'metric'
            }

            response = requests.get(url, params=params, timeout=self.timeout)

            if response.status_code == 200:
                data = response.json()

                weather_info = {
                    'temperature': data['main']['temp'],
                    'feels_like': data['main']['feels_like'],
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'description': data['weather'][0]['description'],
                    'wind_speed': data['wind']['speed'],
                    'city': data['name'],
                    'country': data['sys']['country'],
                    'timestamp': datetime.now().isoformat(),
                    'source': 'openweathermap'
                }

                # Cache the result
                self._cache_data(cache_key, weather_info)

                return weather_info
            else:
                self.logger.error(f"Weather API error: {response.status_code}")
                return None

        except Exception as e:
            self.logger.error(f"Error getting weather: {e}")
            return None

    def _get_mock_weather(self) -> Dict[str, Any]:
        """Get mock weather data for testing"""
        return {
            'temperature': 25,
            'feels_like': 27,
            'humidity': 65,
            'pressure': 1013,
            'description': 'clear sky',
            'wind_speed': 3.5,
            'city': self.config["user"]["location"]["city"],
            'country': self.config["user"]["location"]["country"],
            'timestamp': datetime.now().isoformat(),
            'source': 'mock'
        }

    def get_news(self, topic: str = "technology", limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get news articles for a specific topic

        Args:
            topic: News topic/category
            limit: Maximum number of articles

        Returns:
            List of news articles
        """
        try:
            # Use NewsAPI or similar service
            # For now, return mock data
            mock_news = [
                {
                    'title': f'Latest in {topic.title()}',
                    'description': f'Breaking news and updates in {topic}',
                    'url': 'https://example.com/news',
                    'published_at': datetime.now().isoformat(),
                    'source': 'mock'
                }
            ] * min(limit, 3)

            return mock_news

        except Exception as e:
            self.logger.error(f"Error getting news: {e}")
            return []

    def summarize_webpage(self, url: str) -> Optional[str]:
        """
        Summarize a webpage content

        Args:
            url: URL of webpage to summarize

        Returns:
            Summary text or None if failed
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=self.timeout)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()

                # Get text content
                text = soup.get_text()

                # Clean up text (remove extra whitespace)
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)

                # Simple extractive summarization (take first few sentences)
                sentences = text.split('. ')
                summary = '. '.join(sentences[:5])  # First 5 sentences

                if len(summary) > 500:
                    summary = summary[:497] + "..."

                return summary

            return None

        except Exception as e:
            self.logger.error(f"Error summarizing webpage: {e}")
            return None

    def get_stock_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get stock market information

        Args:
            symbol: Stock symbol

        Returns:
            Stock information or None if failed
        """
        try:
            # This would integrate with a stock API like Alpha Vantage or Yahoo Finance
            # For now, return mock data
            return {
                'symbol': symbol,
                'price': 150.25,
                'change': 2.5,
                'change_percent': 1.69,
                'volume': 1000000,
                'timestamp': datetime.now().isoformat(),
                'source': 'mock'
            }

        except Exception as e:
            self.logger.error(f"Error getting stock info: {e}")
            return None

    def translate_text(self, text: str, target_lang: str = "en", source_lang: str = "auto") -> Optional[str]:
        """
        Translate text between languages

        Args:
            text: Text to translate
            target_lang: Target language code
            source_lang: Source language code ("auto" for detection)

        Returns:
            Translated text or None if failed
        """
        try:
            # This would integrate with Google Translate API or similar
            # For now, return the original text
            return text

        except Exception as e:
            self.logger.error(f"Error translating text: {e}")
            return None

    def get_crypto_price(self, symbol: str = "BTC") -> Optional[Dict[str, Any]]:
        """
        Get cryptocurrency price

        Args:
            symbol: Crypto symbol (BTC, ETH, etc.)

        Returns:
            Crypto price information or None if failed
        """
        try:
            # This would integrate with a crypto API like CoinGecko or CoinMarketCap
            # For now, return mock data
            return {
                'symbol': symbol,
                'price_usd': 45000.0,
                'change_24h': -2.5,
                'change_percent_24h': -5.26,
                'volume_24h': 25000000000,
                'timestamp': datetime.now().isoformat(),
                'source': 'mock'
            }

        except Exception as e:
            self.logger.error(f"Error getting crypto price: {e}")
            return None

    def check_website_status(self, url: str) -> Dict[str, Any]:
        """
        Check if a website is online and get basic info

        Args:
            url: Website URL to check

        Returns:
            Website status information
        """
        try:
            start_time = time.time()
            response = requests.get(url, timeout=self.timeout, allow_redirects=True)
            response_time = time.time() - start_time

            return {
                'url': url,
                'status_code': response.status_code,
                'response_time': round(response_time * 1000, 2),  # ms
                'is_online': response.status_code < 400,
                'redirects_to': response.url if response.url != url else None,
                'timestamp': datetime.now().isoformat()
            }

        except requests.exceptions.RequestException as e:
            return {
                'url': url,
                'status_code': None,
                'response_time': None,
                'is_online': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

    def get_air_quality(self, city: str = None) -> Optional[Dict[str, Any]]:
        """
        Get air quality information

        Args:
            city: City name (uses config default if None)

        Returns:
            Air quality data or None if failed
        """
        try:
            if not self.weather_api_key or self.weather_api_key == "YOUR_OPENWEATHERMAP_API_KEY":
                return self._get_mock_air_quality()

            city = city or self.config["user"]["location"]["city"]

            # OpenWeatherMap Air Quality API
            url = f"{self.weather_base_url}/air_pollution"
            params = {
                'q': city,
                'appid': self.weather_api_key
            }

            response = requests.get(url, params=params, timeout=self.timeout)

            if response.status_code == 200:
                data = response.json()

                if data.get('list'):
                    aq_data = data['list'][0]

                    return {
                        'aqi': aq_data['main']['aqi'],
                        'co': aq_data['components']['co'],
                        'no2': aq_data['components']['no2'],
                        'o3': aq_data['components']['o3'],
                        'pm2_5': aq_data['components']['pm2_5'],
                        'pm10': aq_data['components']['pm10'],
                        'city': city,
                        'timestamp': datetime.now().isoformat(),
                        'source': 'openweathermap'
                    }

            return None

        except Exception as e:
            self.logger.error(f"Error getting air quality: {e}")
            return None

    def _get_mock_air_quality(self) -> Dict[str, Any]:
        """Get mock air quality data"""
        return {
            'aqi': 2,  # Good
            'co': 200,
            'no2': 10,
            'o3': 50,
            'pm2_5': 12,
            'pm10': 20,
            'city': self.config["user"]["location"]["city"],
            'timestamp': datetime.now().isoformat(),
            'source': 'mock'
        }

    def _get_cached_data(self, key: str) -> Optional[Any]:
        """Get data from cache if not expired"""
        if key in self.cache:
            cached_item = self.cache[key]
            if time.time() - cached_item['timestamp'] < self.cache_expiry:
                return cached_item['data']
            else:
                # Remove expired cache entry
                del self.cache[key]

        return None

    def _cache_data(self, key: str, data: Any):
        """Cache data with timestamp"""
        self.cache[key] = {
            'data': data,
            'timestamp': time.time()
        }

    def clear_cache(self):
        """Clear the web skills cache"""
        self.cache.clear()
        self.logger.info("Web skills cache cleared")

    def get_internet_speed(self) -> Dict[str, Any]:
        """
        Test and get internet connection speed

        Returns:
            Internet speed information
        """
        try:
            # This would typically use speedtest-cli or similar
            # For now, return mock data
            return {
                'download_speed': 50.5,  # Mbps
                'upload_speed': 10.2,    # Mbps
                'ping': 25,              # ms
                'timestamp': datetime.now().isoformat(),
                'source': 'mock'
            }

        except Exception as e:
            self.logger.error(f"Error getting internet speed: {e}")
            return {'error': str(e)}

    def scrape_table(self, url: str, table_selector: str = "table") -> List[Dict[str, Any]]:
        """
        Scrape tabular data from a webpage

        Args:
            url: URL to scrape
            table_selector: CSS selector for table

        Returns:
            List of table data dictionaries
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=self.timeout)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                tables = soup.select(table_selector)

                if tables:
                    # Extract data from first table
                    table = tables[0]
                    rows = table.find_all('tr')

                    if rows:
                        # Use first row as headers
                        headers = [header.get_text().strip() for header in rows[0].find_all(['th', 'td'])]

                        # Extract data rows
                        data = []
                        for row in rows[1:]:
                            cells = [cell.get_text().strip() for cell in row.find_all('td')]
                            if cells:
                                row_data = dict(zip(headers, cells))
                                data.append(row_data)

                        return data

            return []

        except Exception as e:
            self.logger.error(f"Error scraping table: {e}")
            return []

    def download_file(self, url: str, save_path: str) -> bool:
        """
        Download a file from URL

        Args:
            url: File URL
            save_path: Local path to save file

        Returns:
            True if successful
        """
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(save_path), exist_ok=True)

            response = requests.get(url, timeout=self.timeout, stream=True)

            if response.status_code == 200:
                with open(save_path, 'wb') as file:
                    for chunk in response.iter_content(chunk_size=8192):
                        file.write(chunk)

                self.logger.info(f"File downloaded to: {save_path}")
                return True

            return False

        except Exception as e:
            self.logger.error(f"Error downloading file: {e}")
            return False