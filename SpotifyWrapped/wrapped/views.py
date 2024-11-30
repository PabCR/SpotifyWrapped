from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from functools import wraps
from .models import SpotifyUser
import requests
import base64
import urllib.parse
from django.utils.crypto import get_random_string

# Utility Functions

def refresh_access_token(refresh_token):
    """
    Refresh the Spotify access token using the provided refresh token.
    """
    print(f"Refreshing access token using refresh token: {refresh_token}")
    token_url = "https://accounts.spotify.com/api/token"
    auth_str = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
    b64_auth_str = base64.b64encode(auth_str.encode()).decode()

    headers = {'Authorization': f"Basic {b64_auth_str}"}
    data = {'grant_type': 'refresh_token', 'refresh_token': refresh_token}

    response = requests.post(token_url, data=data, headers=headers)
    response.raise_for_status()
    return response.json()

def spotify_api_get(endpoint, access_token, params=None):
    """
    Make a GET request to the Spotify API.
    """
    headers = {'Authorization': f'Bearer {access_token}'}
    url = f'https://api.spotify.com/v1/{endpoint}'
    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    return response.json()

# Decorators

def spotify_logout_required(view_func):
    """
    Redirect to home if the user is logged in.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if request.session.get('access_token'):
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def spotify_login_required(view_func):
    """
    Ensure the user is logged in with a valid Spotify session.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        access_token = request.session.get('access_token')
        refresh_token = request.session.get('refresh_token')

        if not access_token and refresh_token:
            try:
                new_token_info = refresh_access_token(refresh_token)
                request.session['access_token'] = new_token_info.get('access_token')
                if 'refresh_token' in new_token_info:
                    request.session['refresh_token'] = new_token_info['refresh_token']
            except requests.RequestException:
                messages.error(request, "Session expired. Please log in again.")
                return redirect('prelogin')
        elif not access_token:
            messages.error(request, "You must be logged in to access this page.")
            return redirect('prelogin')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# Views

@spotify_logout_required
def prelogin(request):
    """
    Show prelogin page for users not logged in.
    """
    return render(request, 'wrapped/prelogin.html')

@spotify_logout_required
def login_view(request):
    """
    Redirect the user to Spotify's authorization page.
    """
    scopes = 'user-read-private user-read-email user-top-read'
    state = get_random_string(16)
    request.session['spotify_auth_state'] = state

    params = {
        'client_id': settings.SPOTIFY_CLIENT_ID,
        'response_type': 'code',
        'redirect_uri': settings.SPOTIFY_REDIRECT_URI,
        'scope': scopes,
        'state': state,
    }
    spotify_login_url = 'https://accounts.spotify.com/authorize?' + urllib.parse.urlencode(params)
    return redirect(spotify_login_url)

def callback_view(request):
    """
    Handle the Spotify callback, exchange code for tokens, and log in the user.
    """
    code = request.GET.get('code')
    state = request.GET.get('state')

    if state != request.session.get('spotify_auth_state'):
        messages.error(request, "State mismatch. Authentication failed.")
        return redirect('prelogin')

    token_url = "https://accounts.spotify.com/api/token"
    auth_str = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
    b64_auth_str = base64.b64encode(auth_str.encode()).decode()

    headers = {'Authorization': f"Basic {b64_auth_str}"}
    data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': settings.SPOTIFY_REDIRECT_URI,
    }

    try:
        response = requests.post(token_url, data=data, headers=headers)
        response.raise_for_status()
        token_info = response.json()
    except requests.RequestException:
        messages.error(request, "Failed to authenticate with Spotify.")
        return redirect('prelogin')

    access_token = token_info.get('access_token')
    refresh_token = token_info.get('refresh_token')
    request.session['access_token'] = access_token
    request.session['refresh_token'] = refresh_token

    try:
        user_info = spotify_api_get('me', access_token)
    except requests.RequestException:
        messages.error(request, "Failed to retrieve user information.")
        return redirect('prelogin')

    try:
        spotify_user, created = SpotifyUser.objects.update_or_create(
            spotify_id=user_info['id'],
            defaults={
                'display_name': user_info.get('display_name', ''),
                'email': user_info.get('email', ''),
                'profile_image_url': user_info.get('images', [{}])[0].get('url', ''),
                'country': user_info.get('country', ''),
                'followers': user_info.get('followers', {}).get('total', 0)
            }
        )
    except Exception:
        messages.error(request, "Failed to save user information.")
        return redirect('prelogin')

    request.session['spotify_user_id'] = spotify_user.id
    return redirect('home')

@spotify_login_required
def home(request):
    """
    Display user's Spotify Wrapped data.
    """
    access_token = request.session['access_token']
    try:
        user_info = spotify_api_get('me', access_token)
        top_artists = spotify_api_get('me/top/artists', access_token, params={'limit': 10}).get('items', [])
        top_tracks = spotify_api_get('me/top/tracks', access_token, params={'limit': 10}).get('items', [])
        total_minutes = sum(track['duration_ms'] for track in top_tracks) // (1000 * 60)
    except requests.RequestException:
        messages.error(request, "Failed to retrieve your Spotify data.")
        return redirect('logout')

    context = {
        'user_info': user_info,
        'top_artists': top_artists,
        'top_tracks': top_tracks,
        'total_minutes': total_minutes,
    }
    return render(request, 'wrapped/home.html', context)

def logout_view(request):
    """
    Log the user out and clear their session.
    """
    request.session.flush()
    messages.success(request, "You have been logged out.")
    return redirect('prelogin')

@spotify_login_required
def profile(request):
    return render(request, 'wrapped/profile.html')

@spotify_login_required
def previous_wrap(request):
    return render(request, 'wrapped/previous_wrap.html')

@spotify_login_required
def delete_account(request):
    """
    Render the delete account confirmation page or handle account deletion.
    """
    if request.method == 'POST':
        user_id = request.session.get('spotify_user_id')

        try:
            # Delete the user from the database
            user = SpotifyUser.objects.get(id=user_id)
            user.delete()

            # Clear the session and log out the user
            request.session.flush()

            # Notify the user
            messages.success(request, "Your account has been successfully deleted.")

            # Redirect to prelogin or home page after account deletion
            return redirect('prelogin')  # Redirect to login page

        except SpotifyUser.DoesNotExist:
            # Handle case where no user is found
            messages.error(request, "No account found to delete.")
            return redirect('home')  # Go back to the home page if user not found

    # If the request is GET, render the delete account confirmation page
    return render(request, 'wrapped/delete_account.html')
