import openai
from django.conf import settings
import spotipy
from spotipy.oauth2 import SpotifyOAuth

openai.api_key = settings.CHATBOT_KEY

def get_spotify_client():
    """
    Initializes and returns a Spotify client with OAuth authentication.

    Returns:
        spotipy.Spotify: A Spotify client authenticated with the user's credentials.
    """
    auth_manager = SpotifyOAuth(
        client_id=settings.SPOTIFY_CLIENT_ID,
        client_secret=settings.SPOTIFY_CLIENT_SECRET,
        redirect_uri="http://127.0.0.1:8000/spotify/callback/",  # Local development URI
        scope="user-top-read"
    )
    return spotipy.Spotify(auth_manager=auth_manager)

def get_user_top_data():
    """
    Retrieves the top tracks and artists for the authenticated Spotify user.

    Returns:
        dict: A dictionary containing:
            - 'tracks' (list of dict): A list of dictionaries with details of the top tracks.
                Each dictionary contains:
                - 'name' (str): The name of the track.
                - 'artist' (str): The name of the track's artist.
                - 'preview_url' (str): A URL for a 30-second preview of the track (if available).
            - 'artists' (list of str): A list of the user's top artist names.
    """
    sp = get_spotify_client()
    
    # Fetch user's top tracks and top artists
    top_tracks = sp.current_user_top_tracks(limit=10)
    top_artists = sp.current_user_top_artists(limit=5)

    # Extract track names and artist names

    tracks = [
        {
            'name': track['name'],
            'artist': track['artists'][0]['name'],
            'preview_url': track['preview_url'],  # Preview URL for 30-second clip
        }
        for track in top_tracks['items'] if track['preview_url']
    ]
    artist_names = [artist['name'] for artist in top_artists['items']]

    return {
        'tracks': tracks,
        'artists': artist_names
    }

def generate_chatbot_response(top_data):
    """
    Generates a personalized chatbot response based on the user's music taste.

    Args:
        top_data (dict): A dictionary containing the user's top artists and tracks.
                        Typically generated using `get_user_top_data()`.

    Returns:
        str: An insightful and fun comment about the user's music taste.
    """
    # Prepare a prompt based on the user's data
    prompt = (
        f"The user has been listening to artists such as {', '.join(top_data['artists'][:3])} "
        f"and tracks like {', '.join([track['name'] for track in top_data['tracks'][:3]])}. "
        f"Generate an insightful and fun comment about their music taste."
    )

    # Call OpenAI's API to generate a response
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=60,
        temperature=0.7
    )

    # Extract the text of the response
    return response.choices[0].text.strip()




