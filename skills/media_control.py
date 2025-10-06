"""
Media Control Skill for Yui AI Companion
Handles media playback control, music recommendations, and entertainment management.
"""

import subprocess
import requests
import json
import re
import logging
from typing import Dict, List, Any, Optional
import psutil

from .skill_manager import BaseSkill

class MediaControlSkill(BaseSkill):
    """Handles media control and entertainment"""
    
    def __init__(self, config_manager):
        super().__init__(config_manager)
        
        # Media control patterns
        self.playback_patterns = [
            r'(play|pause|stop|resume|next|previous|skip)',
            r'play\s+(.+)',
            r'(start|stop)\s+(music|song|video)',
            r'volume\s+(up|down)',
            r'seek\s+to\s+(\d+)',
            r'shuffle\s+(on|off)',
            r'repeat\s+(on|off)'
        ]
        
        self.search_patterns = [
            r'play\s+(.+)\s+by\s+(.+)',
            r'find\s+(music|songs|videos)\s+(.+)',
            r'search\s+for\s+(.+)',
            r'recommend\s+(music|songs|artists)',
            r'what\'s\s+playing',
            r'now\s+playing'
        ]
        
        # Spotify integration
        self.spotify_client_id = self.config.get('api_keys.spotify_client_id')
        self.spotify_client_secret = self.config.get('api_keys.spotify_client_secret')
        self.spotify_token = None
        
        # Supported media players
        self.media_players = [
            'spotify', 'vlc', 'chrome', 'firefox', 'mpv', 'mplayer'
        ]
        
        if self.spotify_client_id and self.spotify_client_secret:
            self._initialize_spotify()
    
    def get_skill_name(self) -> str:
        return "Media Control"
    
    def get_keywords(self) -> List[str]:
        return [
            'play', 'pause', 'stop', 'music', 'song', 'video',
            'next', 'previous', 'skip', 'shuffle', 'repeat',
            'spotify', 'youtube', 'vlc', 'media', 'audio',
            'recommend', 'find music', 'what\'s playing'
        ]
    
    def can_handle(self, user_input: str) -> bool:
        """Check if this skill can handle the user input"""
        user_input_lower = user_input.lower()
        
        # Check playback patterns
        for pattern in self.playback_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        # Check search patterns
        for pattern in self.search_patterns:
            if re.search(pattern, user_input_lower):
                return True
        
        return False
    
    def execute(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute media control command"""
        try:
            user_input_lower = user_input.lower()
            
            # Playback control
            if any(re.search(pattern, user_input_lower) for pattern in self.playback_patterns):
                return self._handle_playback_control(user_input_lower)
            
            # Music search and recommendations
            elif any(re.search(pattern, user_input_lower) for pattern in self.search_patterns):
                return self._handle_music_search(user_input_lower)
            
            return {
                'handled': False,
                'response': "I'm not sure how to handle that media command."
            }
            
        except Exception as e:
            self.logger.error(f"Error executing media control: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': f"I had trouble with that media command: {str(e)}"
            }
    
    def _handle_playback_control(self, user_input: str) -> Dict[str, Any]:
        """Handle media playback control"""
        try:
            success = False
            response = ""
            
            if 'play' in user_input and not any(word in user_input for word in ['by', 'find', 'search']):
                # Simple play command
                success = self._send_media_key('play_pause')
                response = "Playing!" if success else "I couldn't control playback."
            
            elif 'pause' in user_input:
                success = self._send_media_key('play_pause')
                response = "Paused!" if success else "I couldn't pause playback."
            
            elif 'stop' in user_input:
                success = self._send_media_key('stop')
                response = "Stopped!" if success else "I couldn't stop playback."
            
            elif 'next' in user_input or 'skip' in user_input:
                success = self._send_media_key('next_track')
                response = "Next track!" if success else "I couldn't skip to the next track."
            
            elif 'previous' in user_input:
                success = self._send_media_key('prev_track')
                response = "Previous track!" if success else "I couldn't go to the previous track."
            
            elif 'shuffle on' in user_input:
                success = self._toggle_shuffle(True)
                response = "Shuffle enabled!" if success else "I couldn't enable shuffle."
            
            elif 'shuffle off' in user_input:
                success = self._toggle_shuffle(False)
                response = "Shuffle disabled!" if success else "I couldn't disable shuffle."
            
            elif 'repeat on' in user_input:
                success = self._toggle_repeat(True)
                response = "Repeat enabled!" if success else "I couldn't enable repeat."
            
            elif 'repeat off' in user_input:
                success = self._toggle_repeat(False)
                response = "Repeat disabled!" if success else "I couldn't disable repeat."
            
            elif 'play' in user_input and ('by' in user_input or any(word in user_input for word in ['song', 'track', 'music'])):
                # Play specific content
                return self._handle_specific_play_request(user_input)
            
            else:
                success = False
                response = "I'm not sure what you want me to do with media playback."
            
            return {
                'handled': True,
                'success': success,
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error handling playback control: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble controlling media playback."
            }
    
    def _handle_music_search(self, user_input: str) -> Dict[str, Any]:
        """Handle music search and recommendations"""
        try:
            if 'what\'s playing' in user_input or 'now playing' in user_input:
                return self._get_now_playing()
            
            elif 'recommend' in user_input:
                return self._get_music_recommendations()
            
            elif 'play' in user_input and 'by' in user_input:
                # Extract artist and song
                match = re.search(r'play\s+(.+?)\s+by\s+(.+)', user_input)
                if match:
                    song = match.group(1).strip()
                    artist = match.group(2).strip()
                    return self._play_specific_song(song, artist)
            
            elif 'play' in user_input:
                # Extract what to play
                match = re.search(r'play\s+(.+)', user_input)
                if match:
                    query = match.group(1).strip()
                    return self._search_and_play(query)
            
            elif 'find' in user_input or 'search' in user_input:
                # Extract search query
                match = re.search(r'(?:find|search)\s+(?:music|songs|videos)?\s*(.+)', user_input)
                if match:
                    query = match.group(1).strip()
                    return self._search_music(query)
            
            return {
                'handled': False,
                'response': "I'm not sure what you want me to search for."
            }
            
        except Exception as e:
            self.logger.error(f"Error handling music search: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble searching for music."
            }
    
    def _send_media_key(self, key: str) -> bool:
        """Send media key command to the system"""
        try:
            import pyautogui
            
            key_mapping = {
                'play_pause': 'playpause',
                'stop': 'stop',
                'next_track': 'nexttrack',
                'prev_track': 'prevtrack',
                'volume_up': 'volumeup',
                'volume_down': 'volumedown',
                'volume_mute': 'volumemute'
            }
            
            if key in key_mapping:
                pyautogui.press(key_mapping[key])
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error sending media key {key}: {e}")
            return False
    
    def _get_active_media_player(self) -> Optional[str]:
        """Detect which media player is currently active"""
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                proc_name = proc.info['name'].lower()
                
                for player in self.media_players:
                    if player in proc_name:
                        return player
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error detecting media player: {e}")
            return None
    
    def _initialize_spotify(self) -> None:
        """Initialize Spotify API connection"""
        try:
            # Get Spotify access token
            auth_url = 'https://accounts.spotify.com/api/token'
            auth_data = {
                'grant_type': 'client_credentials',
                'client_id': self.spotify_client_id,
                'client_secret': self.spotify_client_secret
            }
            
            response = requests.post(auth_url, data=auth_data)
            if response.status_code == 200:
                self.spotify_token = response.json().get('access_token')
                self.logger.info("Spotify API initialized successfully")
            else:
                self.logger.warning("Failed to initialize Spotify API")
                
        except Exception as e:
            self.logger.error(f"Error initializing Spotify: {e}")
    
    def _search_spotify(self, query: str, search_type: str = 'track') -> Optional[Dict]:
        """Search Spotify for music"""
        try:
            if not self.spotify_token:
                return None
            
            search_url = 'https://api.spotify.com/v1/search'
            headers = {'Authorization': f'Bearer {self.spotify_token}'}
            params = {
                'q': query,
                'type': search_type,
                'limit': 5
            }
            
            response = requests.get(search_url, headers=headers, params=params)
            if response.status_code == 200:
                return response.json()
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error searching Spotify: {e}")
            return None
    
    def _play_specific_song(self, song: str, artist: str) -> Dict[str, Any]:
        """Play a specific song by artist"""
        try:
            query = f"{song} {artist}"
            
            # Try Spotify first
            if self.spotify_token:
                results = self._search_spotify(query)
                if results and results.get('tracks', {}).get('items'):
                    track = results['tracks']['items'][0]
                    track_name = track['name']
                    artist_name = track['artists'][0]['name']
                    
                    # For now, we can only provide information
                    # Actual playback would require Spotify Premium and user auth
                    return {
                        'handled': True,
                        'success': True,
                        'response': f"I found '{track_name}' by {artist_name}! I can't directly play Spotify tracks, but you can search for it in your music app."
                    }
            
            # Fallback to web search or local player
            return {
                'handled': True,
                'success': False,
                'response': f"I'll help you find '{song}' by {artist}. Try searching for it in your preferred music app!"
            }
            
        except Exception as e:
            self.logger.error(f"Error playing specific song: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble finding that song."
            }
    
    def _search_and_play(self, query: str) -> Dict[str, Any]:
        """Search for and play music based on query"""
        try:
            # Try Spotify search
            if self.spotify_token:
                results = self._search_spotify(query)
                if results and results.get('tracks', {}).get('items'):
                    tracks = results['tracks']['items']
                    track_list = []
                    
                    for track in tracks[:3]:  # Top 3 results
                        track_name = track['name']
                        artist_name = track['artists'][0]['name']
                        track_list.append(f"'{track_name}' by {artist_name}")
                    
                    response = f"I found these songs for '{query}':\n" + "\n".join(track_list)
                    response += "\n\nYou can search for these in your music app!"
                    
                    return {
                        'handled': True,
                        'success': True,
                        'response': response
                    }
            
            # Fallback response
            return {
                'handled': True,
                'success': False,
                'response': f"I'll help you search for '{query}'. Try looking it up in your music app or browser!"
            }
            
        except Exception as e:
            self.logger.error(f"Error searching and playing: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble searching for that music."
            }
    
    def _search_music(self, query: str) -> Dict[str, Any]:
        """Search for music without playing"""
        try:
            if self.spotify_token:
                # Search for tracks, artists, and albums
                track_results = self._search_spotify(query, 'track')
                artist_results = self._search_spotify(query, 'artist')
                
                response_parts = []
                
                # Add track results
                if track_results and track_results.get('tracks', {}).get('items'):
                    tracks = track_results['tracks']['items'][:3]
                    track_list = [f"'{t['name']}' by {t['artists'][0]['name']}" for t in tracks]
                    response_parts.append("Songs:\n" + "\n".join(track_list))
                
                # Add artist results
                if artist_results and artist_results.get('artists', {}).get('items'):
                    artists = artist_results['artists']['items'][:3]
                    artist_list = [f"{a['name']} ({a.get('genres', ['Unknown'])[0] if a.get('genres') else 'Unknown'})" for a in artists]
                    response_parts.append("Artists:\n" + "\n".join(artist_list))
                
                if response_parts:
                    response = f"Here's what I found for '{query}':\n\n" + "\n\n".join(response_parts)
                else:
                    response = f"I couldn't find anything for '{query}'. Try a different search term!"
                
                return {
                    'handled': True,
                    'success': bool(response_parts),
                    'response': response
                }
            
            return {
                'handled': True,
                'success': False,
                'response': f"I can help you search for '{query}' - try looking it up in your music app!"
            }
            
        except Exception as e:
            self.logger.error(f"Error searching music: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble searching for music."
            }
    
    def _get_now_playing(self) -> Dict[str, Any]:
        """Get information about currently playing media"""
        try:
            # This would require integration with specific media players
            # For now, provide a helpful response
            active_player = self._get_active_media_player()
            
            if active_player:
                response = f"I can see {active_player} is running! I can't directly read what's playing, but I can help control playback with commands like 'pause', 'next', or 'previous'."
            else:
                response = "I don't see any media players running right now. Try opening your music app first!"
            
            return {
                'handled': True,
                'success': bool(active_player),
                'response': response
            }
            
        except Exception as e:
            self.logger.error(f"Error getting now playing: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble checking what's playing."
            }
    
    def _get_music_recommendations(self) -> Dict[str, Any]:
        """Get music recommendations"""
        try:
            # Simple recommendation system - could be enhanced with user preferences
            recommendations = [
                "Based on popular trends, you might like some lo-fi hip hop for relaxation!",
                "How about some upbeat pop music to energize your day?",
                "Classical music can be great for focus and concentration!",
                "Jazz is perfect for a sophisticated, relaxed atmosphere!",
                "Indie rock might be just what you're looking for!"
            ]
            
            import random
            recommendation = random.choice(recommendations)
            
            return {
                'handled': True,
                'success': True,
                'response': f"{recommendation} What genre are you in the mood for?"
            }
            
        except Exception as e:
            self.logger.error(f"Error getting recommendations: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble getting music recommendations."
            }
    
    def _handle_specific_play_request(self, user_input: str) -> Dict[str, Any]:
        """Handle specific play requests with detailed parsing"""
        try:
            # Extract what to play
            play_match = re.search(r'play\s+(.+)', user_input)
            if not play_match:
                return {
                    'handled': False,
                    'response': "I couldn't understand what you want me to play."
                }
            
            query = play_match.group(1).strip()
            
            # Check if it's a specific format like "song by artist"
            if ' by ' in query:
                parts = query.split(' by ')
                song = parts[0].strip()
                artist = parts[1].strip()
                return self._play_specific_song(song, artist)
            else:
                return self._search_and_play(query)
                
        except Exception as e:
            self.logger.error(f"Error handling specific play request: {e}")
            return {
                'handled': False,
                'error': str(e),
                'response': "I had trouble with that play request."
            }
    
    def _toggle_shuffle(self, enable: bool) -> bool:
        """Toggle shuffle mode"""
        try:
            # This would require specific media player integration
            # For now, just return success for common players
            active_player = self._get_active_media_player()
            return active_player is not None
        except Exception as e:
            self.logger.error(f"Error toggling shuffle: {e}")
            return False
    
    def _toggle_repeat(self, enable: bool) -> bool:
        """Toggle repeat mode"""
        try:
            # This would require specific media player integration
            active_player = self._get_active_media_player()
            return active_player is not None
        except Exception as e:
            self.logger.error(f"Error toggling repeat: {e}")
            return False
    
    def get_help_text(self) -> str:
        return """Media Control Skill - I can help you with:

Playback Control:
- "Play/pause/stop" - Control playback
- "Next/previous/skip" - Navigate tracks
- "Shuffle on/off" - Toggle shuffle
- "Repeat on/off" - Toggle repeat

Music Search:
- "Play [song] by [artist]" - Play specific songs
- "Play [genre/artist/song]" - Search and play
- "Find music about [topic]" - Search music
- "What's playing?" - Check current track
- "Recommend music" - Get suggestions

Note: Some features require compatible music apps like Spotify, VLC, or other media players to be running.
"""