from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from functools import wraps
from .models import SpotifyUser
import requests
import base64
import urllib.parse
from together import Together
from django.utils.crypto import get_random_string

# Utility Functions

def refresh_access_token(refresh_token):
    """
    Refresh the Spotify access token using the provided refresh token.
    """
    print(f"[DEBUG] Refreshing access token using refresh token: {refresh_token}")
    token_url = "https://accounts.spotify.com/api/token"
    auth_str = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
    b64_auth_str = base64.b64encode(auth_str.encode()).decode()

    headers = {'Authorization': f"Basic {b64_auth_str}"}
    data = {'grant_type': 'refresh_token', 'refresh_token': refresh_token}

    response = requests.post(token_url, data=data, headers=headers)
    print(f"[DEBUG] Refresh access token response: {response.status_code}, {response.text}")
    response.raise_for_status()
    return response.json()

def spotify_api_get(endpoint, access_token, params=None):
    """
    Make a GET request to the Spotify API.
    """
    print(f"[DEBUG] Spotify API GET request to endpoint: {endpoint}, params: {params}")
    headers = {'Authorization': f'Bearer {access_token}'}
    url = f'https://api.spotify.com/v1/{endpoint}'
    response = requests.get(url, headers=headers, params=params)
    print(f"[DEBUG] Spotify API GET response: {response.status_code}, {response.text}")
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
            print(f"[DEBUG] User is logged in. Redirecting to home.")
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

        print(f"[DEBUG] Access token: {access_token}, Refresh token: {refresh_token}")

        if not access_token and refresh_token:
            try:
                new_token_info = refresh_access_token(refresh_token)
                request.session['access_token'] = new_token_info.get('access_token')
                if 'refresh_token' in new_token_info:
                    request.session['refresh_token'] = new_token_info['refresh_token']
                print(f"[DEBUG] New token info: {new_token_info}")
            except requests.RequestException as e:
                print(f"[ERROR] Refresh token request failed: {e}")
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
    print("[DEBUG] Rendering prelogin page.")
    return render(request, 'wrapped/prelogin.html')

@spotify_logout_required
def login_view(request):
    """
    Redirect the user to Spotify's authorization page.
    """
    scopes = 'user-read-private user-read-email user-top-read'
    state = get_random_string(16)
    request.session['spotify_auth_state'] = state

    print(f"[DEBUG] Generated state for Spotify login: {state}")

    params = {
        'client_id': settings.SPOTIFY_CLIENT_ID,
        'response_type': 'code',
        'redirect_uri': settings.SPOTIFY_REDIRECT_URI,
        'scope': scopes,
        'state': state,
    }
    spotify_login_url = 'https://accounts.spotify.com/authorize?' + urllib.parse.urlencode(params)
    print(f"[DEBUG] Redirecting to Spotify login URL: {spotify_login_url}")
    return redirect(spotify_login_url)

def callback_view(request):
    """
    Handle the Spotify callback, exchange code for tokens, and log in the user.
    """
    code = request.GET.get('code')
    state = request.GET.get('state')

    print(f"[DEBUG] Callback received code: {code}, state: {state}")

    if state != request.session.get('spotify_auth_state'):
        print("[ERROR] State mismatch. Authentication failed.")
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
        print(f"[DEBUG] Token exchange response: {response.status_code}, {response.text}")
        response.raise_for_status()
        token_info = response.json()
    except requests.RequestException as e:
        print(f"[ERROR] Token exchange failed: {e}")
        messages.error(request, "Failed to authenticate with Spotify.")
        return redirect('prelogin')

    access_token = token_info.get('access_token')
    refresh_token = token_info.get('refresh_token')
    request.session['access_token'] = access_token
    request.session['refresh_token'] = refresh_token

    print(f"[DEBUG] Access token: {access_token}, Refresh token: {refresh_token}")

    try:
        user_info = spotify_api_get('me', access_token)
        print(f"[DEBUG] User info retrieved: {user_info}")
    except requests.RequestException as e:
        print(f"[ERROR] Failed to retrieve user info: {e}")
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
        print(f"[DEBUG] Spotify user {'created' if created else 'updated'}: {spotify_user}")
    except Exception as e:
        print(f"[ERROR] Failed to save user information: {e}")
        messages.error(request, "Failed to save user information.")
        return redirect('prelogin')

    request.session['spotify_user_id'] = spotify_user.id
    return redirect('home')

def openai_api_call(prompt):
    """
    Make a call to OpenAI's Chat API using the provided prompt.
    """
    client = Together(api_key=settings.TOGETHER_API_KEY)
    try:
        # Call the Together API for the model completion
        response = client.chat.completions.create(
            model="meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=512,
            temperature=0.7,
            top_p=0.7,
            top_k=50,
            repetition_penalty=1,
            stop=["<|eot_id|>", "<|eom_id|>"],
            stream=False
        )
        # Get the content from the model's response
        model_output = response.choices[0].message.content
        return model_output
    except requests.exceptions.RequestException as e:
        print(f"Error annotating sentence: {e}")
        return {"Error": str(e)}

    
@spotify_login_required
def home(request):
    """
    Display user's Spotify Wrapped data and generate AI insights.
    """
    access_token = request.session.get('access_token')
    try:
        # Fetch user's Spotify data
        user_info = spotify_api_get('me', access_token)
        top_artists = spotify_api_get('me/top/artists', access_token, params={'limit': 5}).get('items', [])
        top_tracks = spotify_api_get('me/top/tracks', access_token, params={'limit': 5}).get('items', [])
        genres = [artist['genres'] for artist in top_artists]
        flattened_genres = [genre for sublist in genres for genre in sublist]
        genre_summary = ", ".join(flattened_genres[:5])  # Limit to 5 genres for brevity

        # Generate AI description based on user's music preferences
        prompt = f"Describe the personality, thinking style, and clothing preferences of someone who listens to music genres like {genre_summary}. Make sure to space each topic out so it is easy to read."
        personality_description = openai_api_call(prompt)

    except requests.RequestException:
        messages.error(request, "Failed to retrieve your Spotify data.")
        return redirect('logout')
    except RuntimeError as e:
        messages.error(request, f"OpenAI Error: {str(e)}")
        personality_description = "Unable to generate insights at this time."

    context = {
        'user_info': user_info,
        'top_artists': top_artists,
        'top_tracks': top_tracks,
        'personality_description': personality_description,
    }
    return render(request, 'wrapped/home.html', context)


def logout_view(request):
    """
    Log the user out and clear their session.
    """
    print("[DEBUG] Logging out user and clearing session.")
    request.session.flush()
    messages.success(request, "You have been logged out.")
    return redirect('prelogin')

@spotify_login_required
def profile(request):
    print("[DEBUG] Rendering profile page.")
    return render(request, 'wrapped/profile.html')

@spotify_login_required
def previous_wrap(request):
    print("[DEBUG] Rendering previous_wrap page.")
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
    print("[DEBUG] Rendering delete_account page.")
    return render(request, 'wrapped/delete_account.html')

def contact(request):
    """
    Display the Contact Us page.
    """
    return render(request, 'wrapped/contact.html')
