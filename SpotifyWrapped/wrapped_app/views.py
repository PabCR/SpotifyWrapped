from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib import messages
import requests
from django.conf import settings
from functools import wraps

def spotify_login_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if 'access_token' not in request.session:
            messages.error(request, "You must be logged in to access this page.")
            return redirect('prelogin')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def prelogin(request):
    return render(request, 'wrapped_app/prelogin.html')

def login_view(request):
    # Construct the Spotify login URL for OAuth
    spotify_login_url = (
        "https://accounts.spotify.com/authorize"
        f"?client_id={settings.SPOTIFY_CLIENT_ID}"
        "&response_type=code"
        f"&redirect_uri={settings.SPOTIFY_REDIRECT_URI}"
        "&scope=user-read-private user-read-email"  # Adjust scopes as needed
    )
    return redirect(spotify_login_url)

def callback_view(request):
    # Get the authorization code returned by Spotify
    code = request.GET.get('code')
    if not code:
        messages.error(request, "Authentication failed. No code returned.")
        return redirect('prelogin')  # Redirect to prelogin if no code is returned

    # Exchange authorization code for an access token
    token_url = "https://accounts.spotify.com/api/token"
    data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': settings.SPOTIFY_REDIRECT_URI,
        'client_id': settings.SPOTIFY_CLIENT_ID,
        'client_secret': settings.SPOTIFY_CLIENT_SECRET,
    }
    
    response = requests.post(token_url, data=data)
    token_info = response.json()

    if 'access_token' in token_info:
        access_token = token_info['access_token']
        # Store the access token in the session for later use
        request.session['access_token'] = access_token
        return redirect('home')  # Redirect to home page after successful login
    else:
        messages.error(request, "Failed to retrieve access token.")
        return redirect('prelogin')

@spotify_login_required
def home(request):
    # Use the access token from the session to fetch user-specific data
    access_token = request.session.get('access_token')
    user_data = {}
    
    if access_token:
        # Request user profile information from Spotify API
        user_info_url = "https://api.spotify.com/v1/me"
        headers = {
            'Authorization': f'Bearer {access_token}',
        }
        user_info_response = requests.get(user_info_url, headers=headers)
        if user_info_response.status_code == 200:
            user_data = user_info_response.json()

    return render(request, 'wrapped_app/home.html', {'user_data': user_data})

def logout_view(request):
    # Logs the user out and clears the session
    logout(request)
    request.session.flush()  # Clear session data
    messages.success(request, "You have been logged out.")
    return redirect('prelogin')
