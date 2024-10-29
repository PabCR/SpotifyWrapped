from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
import requests
from django.conf import settings

def prelogin(request):
    return render(request, 'wrapped_app/prelogin.html')

def login_view(request):
    # Construct the Spotify login URL
    spotify_login_url = (
        "https://accounts.spotify.com/authorize"
        f"?client_id={settings.SPOTIFY_CLIENT_ID}"
        "&response_type=code"
        f"&redirect_uri={settings.SPOTIFY_REDIRECT_URI}"
        "&scope=user-read-private user-read-email"  # Adjust scopes as needed
    )
    return redirect(spotify_login_url)

def callback_view(request):
    code = request.GET.get('code')  # Get the authorization code from the query parameters
    if not code:
        messages.error(request, "Authentication failed. No code returned.")
        return redirect('prelogin')  # Redirect to prelogin if no code is returned

    # Exchange the authorization code for an access token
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
        # Store the access token in the session or database as needed
        request.session['access_token'] = access_token
        return redirect('home')  # Redirect to the home page after successful login
    else:
        messages.error(request, "Failed to retrieve access token.")
        return redirect('prelogin')

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        else:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect('home')
    return render(request, 'wrapped_app/register.html')

def home(request):
    # You can fetch user-specific data from Spotify using the access token if needed
    access_token = request.session.get('access_token')
    user_data = {}
    
    if access_token:
        # Optionally, make a request to the Spotify API to get user info
        user_info_url = "https://api.spotify.com/v1/me"
        headers = {
            'Authorization': f'Bearer {access_token}',
        }
        user_info_response = requests.get(user_info_url, headers=headers)
        if user_info_response.status_code == 200:
            user_data = user_info_response.json()

    return render(request, 'wrapped_app/home.html', {'user_data': user_data})

