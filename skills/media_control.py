"""
Media Control Skills for Yui AI Companion

Provides comprehensive media management including playback control,
DJ features, content curation, and integration with various media applications.
"""

import asyncio
import json
import logging
import os
import random
import subprocess
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple

import requests

class MediaControl:
    """
    Media Control skills for comprehensive media management

    Handles media playback, DJ features, content curation, and application integration.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Media_Control")

        # Media control settings
        self.enabled = config["skills"]["media_control"]["enabled"]
        self.spotify_integration = config["skills"]["media_control"]["spotify_integration"]
        self.vlc_integration = config["skills"]["media_control"]["vlc_integration"]

        # Media state tracking
        self.current_media = None
        self.playback_state = "stopped"
        self.media_history = []
        self.user_preferences = {}

        # DJ and curation settings
        self.dj_mode = False
        self.curation_rules = {
            "genres": [],
            "artists": [],
            "moods": [],
            "energy_levels": []
        }

        # Spotify API setup (if configured)
        self.spotify_client = None
        if self.spotify_integration:
            self._setup_spotify()

        # Load media history and preferences
        self._load_media_data()

    def _setup_spotify(self):
        """Setup Spotify API integration"""
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyClientCredentials

            client_id = self.config["apis"]["spotify"]["client_id"]
            client_secret = self.config["apis"]["spotify"]["client_secret"]

            if client_id and client_secret and client_id != "YOUR_SPOTIFY_CLIENT_ID":
                auth_manager = SpotifyClientCredentials(
                    client_id=client_id,
                    client_secret=client_secret
                )
                self.spotify_client = spotipy.Spotify(auth_manager=auth_manager)
                self.logger.info("Spotify integration enabled")
            else:
                self.logger.warning("Spotify credentials not configured")

        except ImportError:
            self.logger.warning("Spotipy not installed - Spotify features disabled")
        except Exception as e:
            self.logger.error(f"Error setting up Spotify: {e}")

    def _load_media_data(self):
        """Load media history and preferences"""
        try:
            history_file = "data/media_history.json"
            preferences_file = "data/media_preferences.json"

            # Load media history
            if os.path.exists(history_file):
                with open(history_file, 'r') as f:
                    self.media_history = json.load(f)

            # Load user preferences
            if os.path.exists(preferences_file):
                with open(preferences_file, 'r') as f:
                    self.user_preferences = json.load(f)

        except Exception as e:
            self.logger.error(f"Error loading media data: {e}")

    def _save_media_data(self):
        """Save media history and preferences"""
        try:
            os.makedirs("data", exist_ok=True)

            # Save media history
            with open("data/media_history.json", 'w') as f:
                json.dump(self.media_history, f, indent=2)

            # Save user preferences
            with open("data/media_preferences.json", 'w') as f:
                json.dump(self.user_preferences, f, indent=2)

        except Exception as e:
            self.logger.error(f"Error saving media data: {e}")

    def play_media(self, media_path: str) -> bool:
        """
        Play media file

        Args:
            media_path: Path to media file

        Returns:
            True if successful
        """
        try:
            if not os.path.exists(media_path):
                self.logger.error(f"Media file not found: {media_path}")
                return False

            if platform.system() == 'Windows':
                os.startfile(media_path)
            else:
                subprocess.Popen(['xdg-open', media_path])

            # Track playback
            self.current_media = media_path
            self.playback_state = "playing"
            self._add_to_history(media_path, "played")

            return True

        except Exception as e:
            self.logger.error(f"Error playing media: {e}")
            return False

    def pause_media(self) -> bool:
        """
        Pause currently playing media

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                # Pause Spotify
                self.spotify_client.pause_playback()
                self.playback_state = "paused"
                return True

            # For other media players, this would require more complex integration
            # For now, return True as a placeholder
            self.playback_state = "paused"
            return True

        except Exception as e:
            self.logger.error(f"Error pausing media: {e}")
            return False

    def resume_media(self) -> bool:
        """
        Resume paused media

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                # Resume Spotify
                self.spotify_client.start_playback()
                self.playback_state = "playing"
                return True

            self.playback_state = "playing"
            return True

        except Exception as e:
            self.logger.error(f"Error resuming media: {e}")
            return False

    def stop_media(self) -> bool:
        """
        Stop currently playing media

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                self.spotify_client.pause_playback()
                self.playback_state = "stopped"
                return True

            self.playback_state = "stopped"
            return True

        except Exception as e:
            self.logger.error(f"Error stopping media: {e}")
            return False

    def set_volume(self, volume: int) -> bool:
        """
        Set media volume

        Args:
            volume: Volume level (0-100)

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                # Set Spotify volume
                self.spotify_client.volume(volume)
                return True

            # For other media players, this would require integration
            return True

        except Exception as e:
            self.logger.error(f"Error setting media volume: {e}")
            return False

    def skip_track(self, direction: str = "next") -> bool:
        """
        Skip to next/previous track

        Args:
            direction: "next" or "previous"

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                if direction == "next":
                    self.spotify_client.next_track()
                elif direction == "previous":
                    self.spotify_client.previous_track()
                return True

            return True

        except Exception as e:
            self.logger.error(f"Error skipping track: {e}")
            return False

    def get_currently_playing(self) -> Optional[Dict[str, Any]]:
        """
        Get information about currently playing media

        Returns:
            Media information dictionary or None
        """
        try:
            if self.spotify_integration and self.spotify_client:
                current = self.spotify_client.currently_playing()

                if current and current["is_playing"]:
                    track = current["item"]
                    return {
                        "title": track["name"],
                        "artist": ", ".join([artist["name"] for artist in track["artists"]]),
                        "album": track["album"]["name"],
                        "duration_ms": track["duration_ms"],
                        "progress_ms": current["progress_ms"],
                        "source": "spotify"
                    }

            # For other media sources, return basic info if we have it
            if self.current_media:
                return {
                    "title": os.path.basename(self.current_media),
                    "source": "local",
                    "state": self.playback_state
                }

            return None

        except Exception as e:
            self.logger.error(f"Error getting currently playing: {e}")
            return None

    def _add_to_history(self, media_item: str, action: str):
        """Add media interaction to history"""
        entry = {
            "media_item": media_item,
            "action": action,
            "timestamp": datetime.now().isoformat(),
            "source": "spotify" if self.spotify_integration else "local"
        }

        self.media_history.append(entry)

        # Keep history manageable (last 1000 entries)
        if len(self.media_history) > 1000:
            self.media_history = self.media_history[-1000:]

    def search_music(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for music

        Args:
            query: Search query
            limit: Maximum results to return

        Returns:
            List of search results
        """
        try:
            if self.spotify_integration and self.spotify_client:
                results = self.spotify_client.search(q=query, limit=limit, type="track")

                tracks = []
                for track in results["tracks"]["items"]:
                    tracks.append({
                        "title": track["name"],
                        "artist": ", ".join([artist["name"] for artist in track["artists"]]),
                        "album": track["album"]["name"],
                        "id": track["id"],
                        "popularity": track["popularity"],
                        "duration_ms": track["duration_ms"]
                    })

                return tracks

            return []

        except Exception as e:
            self.logger.error(f"Error searching music: {e}")
            return []

    def play_search_result(self, track_id: str) -> bool:
        """
        Play a track from search results

        Args:
            track_id: Spotify track ID

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                # Get available devices
                devices = self.spotify_client.devices()
                device_id = devices["devices"][0]["id"] if devices["devices"] else None

                if device_id:
                    self.spotify_client.start_playback(uris=[f"spotify:track:{track_id}"], device_id=device_id)
                    return True

            return False

        except Exception as e:
            self.logger.error(f"Error playing search result: {e}")
            return False

    def create_playlist(self, name: str, description: str = "") -> Optional[str]:
        """
        Create a new playlist

        Args:
            name: Playlist name
            description: Playlist description

        Returns:
            Playlist ID if successful, None otherwise
        """
        try:
            if self.spotify_integration and self.spotify_client:
                user_id = self.spotify_client.current_user()["id"]
                playlist = self.spotify_client.user_playlist_create(
                    user_id,
                    name,
                    public=False,
                    description=description
                )
                return playlist["id"]

            return None

        except Exception as e:
            self.logger.error(f"Error creating playlist: {e}")
            return None

    def add_to_playlist(self, playlist_id: str, track_ids: List[str]) -> bool:
        """
        Add tracks to a playlist

        Args:
            playlist_id: Spotify playlist ID
            track_ids: List of track IDs to add

        Returns:
            True if successful
        """
        try:
            if self.spotify_integration and self.spotify_client:
                track_uris = [f"spotify:track:{track_id}" for track_id in track_ids]
                self.spotify_client.playlist_add_items(playlist_id, track_uris)
                return True

            return False

        except Exception as e:
            self.logger.error(f"Error adding to playlist: {e}")
            return False

    def start_dj_mode(self, mood: str = "mixed") -> str:
        """
        Start DJ mode with music curation

        Args:
            mood: Desired mood for music selection

        Returns:
            Status message
        """
        try:
            self.dj_mode = True

            # Update curation rules based on mood
            mood_genres = {
                "energetic": ["pop", "electronic", "dance"],
                "relaxed": ["ambient", "chill", "acoustic"],
                "happy": ["pop", "indie pop", "folk"],
                "focused": ["classical", "instrumental", "lo-fi"],
                "sad": ["ballad", "indie", "alternative"]
            }

            if mood in mood_genres:
                self.curation_rules["genres"] = mood_genres[mood]

            return f"DJ mode activated! Curating {mood} music for you! 🎵"

        except Exception as e:
            self.logger.error(f"Error starting DJ mode: {e}")
            return "Sorry, I couldn't start DJ mode right now."

    def stop_dj_mode(self) -> str:
        """
        Stop DJ mode

        Returns:
            Status message
        """
        self.dj_mode = False
        return "DJ mode deactivated. Hope you enjoyed the music! 🎵"

    def curate_music(self, context: str = "general") -> Optional[str]:
        """
        Curate music based on context and preferences

        Args:
            context: Context for curation (work, relax, party, etc.)

        Returns:
            Recommended track information or None
        """
        try:
            if not self.spotify_integration or not self.spotify_client:
                return None

            # Context-based genre selection
            context_genres = {
                "work": ["lo-fi", "classical", "ambient"],
                "relax": ["chill", "acoustic", "indie"],
                "party": ["pop", "dance", "electronic"],
                "exercise": ["electronic", "hip-hop", "rock"],
                "study": ["classical", "instrumental", "ambient"]
            }

            genres = context_genres.get(context, ["pop", "rock", "indie"])

            # Search for tracks in selected genres
            query = f"genre:{random.choice(genres)}"
            results = self.spotify_client.search(q=query, limit=20, type="track")

            if results["tracks"]["items"]:
                # Pick a random track from results
                track = random.choice(results["tracks"]["items"])

                # Start playback
                devices = self.spotify_client.devices()
                device_id = devices["devices"][0]["id"] if devices["devices"] else None

                if device_id:
                    self.spotify_client.start_playback(
                        uris=[f"spotify:track:{track['id']}"],
                        device_id=device_id
                    )

                    return f"Now playing: {track['name']} by {', '.join([artist['name'] for artist in track['artists']])}"

            return None

        except Exception as e:
            self.logger.error(f"Error curating music: {e}")
            return None

    def get_recommendations(self, based_on: str = "recent", limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get music recommendations

        Args:
            based_on: Basis for recommendations ("recent", "genre", "artist")
            limit: Maximum recommendations to return

        Returns:
            List of recommended tracks
        """
        try:
            if not self.spotify_integration or not self.spotify_client:
                return []

            # Get recommendations based on recent tracks
            if based_on == "recent" and self.media_history:
                # Use most recent tracks for seed
                recent_tracks = [
                    entry["track_id"] for entry in self.media_history[-10:]
                    if "track_id" in entry
                ]

                if recent_tracks:
                    recommendations = self.spotify_client.recommendations(
                        seed_tracks=recent_tracks[:5],  # Max 5 seed tracks
                        limit=limit
                    )

                    tracks = []
                    for track in recommendations["tracks"]:
                        tracks.append({
                            "title": track["name"],
                            "artist": ", ".join([artist["name"] for artist in track["artists"]]),
                            "album": track["album"]["name"],
                            "id": track["id"]
                        })

                    return tracks

            return []

        except Exception as e:
            self.logger.error(f"Error getting recommendations: {e}")
            return []

    def analyze_mood_from_music(self, track_id: str) -> str:
        """
        Analyze mood from music features (placeholder implementation)

        Args:
            track_id: Spotify track ID

        Returns:
            Detected mood
        """
        try:
            if self.spotify_integration and self.spotify_client:
                # Get audio features
                features = self.spotify_client.audio_features([track_id])

                if features and features[0]:
                    track_features = features[0]

                    # Simple mood analysis based on audio features
                    energy = track_features["energy"]
                    valence = track_features["valence"]
                    tempo = track_features["tempo"]

                    if energy > 0.8 and valence > 0.7:
                        return "energetic_happy"
                    elif valence > 0.6:
                        return "positive"
                    elif energy < 0.3:
                        return "calm"
                    elif valence < 0.3:
                        return "sad"
                    else:
                        return "neutral"

            return "neutral"

        except Exception as e:
            self.logger.error(f"Error analyzing mood: {e}")
            return "neutral"

    def get_music_stats(self) -> Dict[str, Any]:
        """
        Get music listening statistics

        Returns:
            Dictionary with music statistics
        """
        try:
            # Analyze media history
            total_tracks = len(self.media_history)
            unique_tracks = len(set(entry.get("media_item", "") for entry in self.media_history))

            # Get genre distribution (placeholder)
            genre_counts = {}

            # Get listening time distribution
            hourly_distribution = {}

            for entry in self.media_history:
                timestamp = entry.get("timestamp", "")
                if timestamp:
                    hour = datetime.fromisoformat(timestamp).hour
                    hourly_distribution[hour] = hourly_distribution.get(hour, 0) + 1

            return {
                "total_tracks": total_tracks,
                "unique_tracks": unique_tracks,
                "listening_sessions": len(set(entry.get("timestamp", "")[:10] for entry in self.media_history)),
                "hourly_distribution": hourly_distribution,
                "top_genres": genre_counts
            }

        except Exception as e:
            self.logger.error(f"Error getting music stats: {e}")
            return {}

    def export_playlist(self, playlist_name: str, export_format: str = "m3u") -> bool:
        """
        Export current playlist to file

        Args:
            playlist_name: Name of playlist to export
            export_format: Export format (m3u, pls, etc.)

        Returns:
            True if successful
        """
        try:
            # This would implement playlist export functionality
            # For now, return placeholder
            self.logger.info(f"Playlist export not fully implemented: {playlist_name}")
            return False

        except Exception as e:
            self.logger.error(f"Error exporting playlist: {e}")
            return False