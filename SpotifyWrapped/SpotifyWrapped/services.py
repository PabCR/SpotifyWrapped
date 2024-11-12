from django.conf import settings
import spotipy
from spotipy.oauth2 import SpotifyOAuth

def get_spotify_client():
    """
    Initializes and returns a Spotify client with OAuth authentication.
    """
    auth_manager = SpotifyOAuth(
        client_id=settings.SPOTIFY_CLIENT_ID,
        client_secret=settings.SPOTIFY_CLIENT_SECRET,
        redirect_uri="http://127.0.0.1:8000/spotify/callback/",  # Local development URI
        scope="user-top-read"
    )
    return spotipy.Spotify(auth_manager=auth_manager)





