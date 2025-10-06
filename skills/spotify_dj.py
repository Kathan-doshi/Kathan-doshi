from __future__ import annotations
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from core.config import AppConfig


class SpotifyDJ:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=config.integrations.spotify.client_id,
            client_secret=config.integrations.spotify.client_secret,
            redirect_uri=config.integrations.spotify.redirect_uri,
            scope="user-read-playback-state,user-modify-playback-state"
        ))

    def play_track(self, uri: str) -> None:
        self.sp.start_playback(uris=[uri])

    def pause(self) -> None:
        self.sp.pause_playback()

    def resume(self) -> None:
        self.sp.start_playback()
