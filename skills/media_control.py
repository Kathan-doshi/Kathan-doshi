"""
Media Control Module
Tiered media control: Media Center, DJ (Spotify), and Curator
"""
import subprocess
import requests
from typing import Optional, Dict, List
import base64
from datetime import datetime, timedelta


class MediaControl:
    """
    Three-tiered media control system:
    1. Media Center - Control any media playing on the system
    2. The DJ - Deep integration with Spotify API
    3. The Curator - Proactive recommendations based on history
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        
        # Spotify credentials
        self.spotify_client_id = self.config.get('api_keys.spotify_client_id')
        self.spotify_client_secret = self.config.get('api_keys.spotify_client_secret')
        self.spotify_token = None
        self.spotify_token_expires = None
        
        # Media history for curation
        self.listening_history = []
    
    # === Media Center - Universal Media Control ===
    
    def get_current_media(self) -> Optional[Dict[str, str]]:
        """Get currently playing media info"""
        try:
            # Try getting info from MPRIS (works with VLC, Spotify, Chrome, etc.)
            result = subprocess.run(
                ['playerctl', 'metadata', '--format', '{{title}}|||{{artist}}|||{{album}}'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0 and result.stdout.strip():
                parts = result.stdout.strip().split('|||')
                return {
                    'title': parts[0] if len(parts) > 0 else 'Unknown',
                    'artist': parts[1] if len(parts) > 1 else 'Unknown',
                    'album': parts[2] if len(parts) > 2 else 'Unknown'
                }
            
            return None
        except Exception as e:
            print(f"Error getting media info: {e}")
            return None
    
    def play_pause(self) -> bool:
        """Toggle play/pause for current media"""
        try:
            subprocess.run(['playerctl', 'play-pause'], check=True)
            return True
        except Exception as e:
            print(f"Error toggling play/pause: {e}")
            return False
    
    def next_track(self) -> bool:
        """Skip to next track"""
        try:
            subprocess.run(['playerctl', 'next'], check=True)
            return True
        except Exception as e:
            print(f"Error skipping to next track: {e}")
            return False
    
    def previous_track(self) -> bool:
        """Go to previous track"""
        try:
            subprocess.run(['playerctl', 'previous'], check=True)
            return True
        except Exception as e:
            print(f"Error going to previous track: {e}")
            return False
    
    def stop_media(self) -> bool:
        """Stop all media playback"""
        try:
            subprocess.run(['playerctl', 'stop'], check=True)
            return True
        except Exception as e:
            print(f"Error stopping media: {e}")
            return False
    
    def get_playback_status(self) -> Optional[str]:
        """Get playback status (Playing, Paused, Stopped)"""
        try:
            result = subprocess.run(['playerctl', 'status'], capture_output=True, text=True)
            return result.stdout.strip() if result.returncode == 0 else None
        except Exception as e:
            print(f"Error getting playback status: {e}")
            return None
    
    # === The DJ - Spotify Integration ===
    
    def _get_spotify_token(self) -> Optional[str]:
        """Get Spotify access token"""
        # Check if we have a valid token
        if self.spotify_token and self.spotify_token_expires:
            if datetime.now() < self.spotify_token_expires:
                return self.spotify_token
        
        # Get new token
        if not self.spotify_client_id or not self.spotify_client_secret:
            print("Spotify credentials not configured")
            return None
        
        try:
            # Encode credentials
            credentials = f"{self.spotify_client_id}:{self.spotify_client_secret}"
            credentials_b64 = base64.b64encode(credentials.encode()).decode()
            
            # Request token
            response = requests.post(
                'https://accounts.spotify.com/api/token',
                headers={
                    'Authorization': f'Basic {credentials_b64}',
                    'Content-Type': 'application/x-www-form-urlencoded'
                },
                data={'grant_type': 'client_credentials'}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.spotify_token = data['access_token']
                expires_in = data['expires_in']
                self.spotify_token_expires = datetime.now() + timedelta(seconds=expires_in)
                return self.spotify_token
            
            return None
        except Exception as e:
            print(f"Error getting Spotify token: {e}")
            return None
    
    def search_spotify(self, query: str, search_type: str = 'track', limit: int = 10) -> Optional[List[Dict]]:
        """
        Search Spotify
        
        Args:
            query: Search query
            search_type: 'track', 'artist', 'album', or 'playlist'
            limit: Number of results
        
        Returns:
            List of results
        """
        token = self._get_spotify_token()
        if not token:
            return None
        
        try:
            response = requests.get(
                'https://api.spotify.com/v1/search',
                headers={'Authorization': f'Bearer {token}'},
                params={
                    'q': query,
                    'type': search_type,
                    'limit': limit
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                results = []
                items = data.get(f"{search_type}s", {}).get('items', [])
                
                for item in items:
                    if search_type == 'track':
                        results.append({
                            'name': item['name'],
                            'artist': ', '.join([a['name'] for a in item['artists']]),
                            'album': item['album']['name'],
                            'uri': item['uri'],
                            'preview_url': item.get('preview_url')
                        })
                    elif search_type == 'artist':
                        results.append({
                            'name': item['name'],
                            'genres': item.get('genres', []),
                            'uri': item['uri']
                        })
                
                return results
            
            return None
        except Exception as e:
            print(f"Error searching Spotify: {e}")
            return None
    
    def get_recommendations(self, seed_tracks: List[str] = None, seed_artists: List[str] = None) -> Optional[List[Dict]]:
        """
        Get Spotify recommendations
        
        Args:
            seed_tracks: List of track URIs
            seed_artists: List of artist URIs
        
        Returns:
            List of recommended tracks
        """
        token = self._get_spotify_token()
        if not token:
            return None
        
        try:
            params = {}
            if seed_tracks:
                params['seed_tracks'] = ','.join(seed_tracks)
            if seed_artists:
                params['seed_artists'] = ','.join(seed_artists)
            
            response = requests.get(
                'https://api.spotify.com/v1/recommendations',
                headers={'Authorization': f'Bearer {token}'},
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                tracks = data.get('tracks', [])
                
                return [{
                    'name': track['name'],
                    'artist': ', '.join([a['name'] for a in track['artists']]),
                    'uri': track['uri']
                } for track in tracks]
            
            return None
        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return None
    
    def play_spotify_track(self, track_uri: str) -> bool:
        """
        Play a Spotify track (requires Spotify Premium and active device)
        Note: This requires user authorization with OAuth, not just client credentials
        """
        # This is a simplified version - full implementation would need OAuth flow
        print(f"To play {track_uri}, please use the Spotify app")
        return False
    
    # === The Curator - Proactive Recommendations ===
    
    def add_to_history(self, media_info: Dict[str, str]) -> None:
        """Add media to listening history"""
        entry = {
            **media_info,
            'timestamp': datetime.now().isoformat()
        }
        self.listening_history.append(entry)
        
        # Keep only last 1000 entries
        if len(self.listening_history) > 1000:
            self.listening_history = self.listening_history[-1000:]
    
    def get_listening_stats(self) -> Dict:
        """Get statistics about listening history"""
        if not self.listening_history:
            return {}
        
        artists = {}
        for entry in self.listening_history:
            artist = entry.get('artist', 'Unknown')
            artists[artist] = artists.get(artist, 0) + 1
        
        top_artists = sorted(artists.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'total_tracks': len(self.listening_history),
            'top_artists': [{'name': name, 'count': count} for name, count in top_artists],
            'recent_tracks': self.listening_history[-10:]
        }
    
    def curate_recommendations(self) -> Optional[List[Dict]]:
        """
        Generate curated recommendations based on listening history
        """
        stats = self.get_listening_stats()
        
        if not stats or not stats.get('top_artists'):
            return None
        
        # Get top artists and search for similar music
        top_artists = [artist['name'] for artist in stats['top_artists'][:3]]
        
        recommendations = []
        for artist in top_artists:
            results = self.search_spotify(artist, search_type='artist', limit=1)
            if results:
                # Get recommendations based on this artist
                artist_uri = results[0]['uri']
                recs = self.get_recommendations(seed_artists=[artist_uri])
                if recs:
                    recommendations.extend(recs[:5])
        
        return recommendations[:10] if recommendations else None
    
    # === VLC Specific Control ===
    
    def control_vlc(self, command: str) -> bool:
        """
        Control VLC media player
        Commands: play, pause, stop, next, previous, fullscreen
        """
        try:
            # VLC HTTP interface commands (if enabled)
            # This is a simplified version
            vlc_commands = {
                'play': 'pl_play',
                'pause': 'pl_pause',
                'stop': 'pl_stop',
                'next': 'pl_next',
                'previous': 'pl_previous',
                'fullscreen': 'fullscreen'
            }
            
            if command in vlc_commands:
                # Would send HTTP request to VLC's web interface
                # For now, use playerctl as fallback
                return self.play_pause() if command in ['play', 'pause'] else False
            
            return False
        except Exception as e:
            print(f"Error controlling VLC: {e}")
            return False
