# wrapped_app/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from .forms import FeedbackForm
from django.conf import settings
from django.contrib import messages
from django.utils import timezone
from functools import wraps
import requests
import base64
import logging
import json
import urllib.parse
from together import Together
from collections import Counter
from .models import (
    SpotifyUser, WrappedData, Genre, Artist, Track, WrappedArtist, WrappedTrack
)



logger = logging.getLogger(__name__)
def contact_developers(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            message = form.cleaned_data['message']
            
            # Send email
            send_mail(
                subject="New Feedback from Spotify Wrapped User",
                message=f"From: {email}\n\nMessage:\n{message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=['your_email@example.com'],  # Replace with your email
            )
            
            return redirect('home')  # Redirect to the home page
    else:
        form = FeedbackForm()

    return render(request, 'wrapped/contact.html', {'form': form})

# Authentication Decorator
def spotify_login_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.session.get('access_token'):
            messages.error(request, "You must be logged in to access this page.")
            return redirect('prelogin')
        return view_func(request, *args, **kwargs)
    pass
    return _wrapped_view

# Prelogin View
def prelogin(request):
    logger.debug("Entered prelogin view")
    if request.session.get('access_token'):
        logger.debug("User is already logged in, redirecting to home")
        return redirect('home')
    logger.debug("Rendering prelogin template")
    return render(request, 'wrapped/prelogin.html')

# Login View
def login_view(request):
    logger.debug("Entered login_view")
    if request.user.is_authenticated:
        logger.debug("User is authenticated, redirecting to home")
        return redirect('home')

    # Define the required scopes
    scopes = 'user-read-private user-read-email user-top-read user-read-recently-played'
    encoded_scopes = urllib.parse.quote(scopes)

    # Construct the Spotify login URL for OAuth
    spotify_login_url = (
        "https://accounts.spotify.com/authorize"
        f"?client_id={settings.SPOTIFY_CLIENT_ID}"
        "&response_type=code"
        f"&redirect_uri={settings.SPOTIFY_REDIRECT_URI}"
        f"&scope={encoded_scopes}"
        "&show_dialog=true"  # Force the login dialog to appear
    )
    logger.debug(f"Redirecting to Spotify login URL: {spotify_login_url}")
    return redirect(spotify_login_url)

# Callback View
def callback_view(request):
    logger.debug("Entered callback_view")
    code = request.GET.get('code')
    if not code:
        logger.error("Authentication failed. No code returned.")
        messages.error(request, "Authentication failed. No code returned.")
        return redirect('prelogin')

    # Exchange authorization code for an access token
    token_url = "https://accounts.spotify.com/api/token"
    auth_str = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
    b64_auth_str = base64.b64encode(auth_str.encode()).decode()

    headers = {
        'Authorization': f"Basic {b64_auth_str}",
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': settings.SPOTIFY_REDIRECT_URI,
    }

    try:
        response = requests.post(token_url, data=data, headers=headers)
        response.raise_for_status()
        token_info = response.json()
        logger.debug(f"Token info received: {token_info}")
    except requests.RequestException as e:
        logger.error(f"Access token exchange failed: {e}")
        messages.error(request, "Failed to retrieve access token.")
        return redirect('prelogin')

    access_token = token_info.get('access_token')
    if not access_token:
        logger.error("No access token in response.")
        messages.error(request, "Failed to retrieve access token.")
        return redirect('prelogin')
    request.session['access_token'] = access_token
    logger.debug(f"Access token saved to session.")

    # Fetch user profile information
    headers = {'Authorization': f'Bearer {access_token}'}
    user_info_url = "https://api.spotify.com/v1/me"

    try:
        user_info_response = requests.get(user_info_url, headers=headers)
        user_info_response.raise_for_status()
        user_info = user_info_response.json()
        logger.debug(f"User info received: {user_info}")
    except requests.RequestException as e:
        logger.error(f"Failed to retrieve user info: {e}")
        messages.error(request, "Failed to retrieve user information.")
        return redirect('prelogin')

    # Save user info to database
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
        logger.debug(f"Spotify user saved to database: {spotify_user}")
    except Exception as e:
        logger.error(f"Database operation failed: {e}")
        messages.error(request, "Failed to save user information.")
        return redirect('prelogin')

    # Save user info and ID in the session
    request.session['user_info'] = user_info
    request.session['spotify_user_id'] = spotify_user.id
    logger.debug(f"User info and Spotify user ID saved to session.")

    return redirect('home')


# Home View with Time Range Selection

@spotify_login_required
def home(request):
    logger.debug("Entered home view")
    access_token = request.session.get('access_token')
    time_range = request.GET.get('time_range', 'medium_term')  # Default to 'medium_term'
    length = request.GET.get('length', '10')  # Default to 10 top items
    logger.debug(f"Selected time range: {time_range}")
    logger.debug(f"Selected length: {length}")

    # Map time_range to a human-readable label
    time_range_labels = {
        'short_term': 'last 4 weeks',
        'medium_term': 'last 6 months',
        'long_term': 'all time',
    }
    time_range_label = time_range_labels.get(time_range, 'last 6 months')

    try:
        length = int(length)
    except ValueError:
        length = 10
    logger.debug(f"Length converted to integer: {length}")

    headers = {'Authorization': f'Bearer {access_token}'}

    try:
        # Fetch user profile data
        user_info_url = "https://api.spotify.com/v1/me"
        user_info_response = requests.get(user_info_url, headers=headers)
        user_info_response.raise_for_status()
        user_info = user_info_response.json()

        # Fetch user's top artists
        top_artists_url = "https://api.spotify.com/v1/me/top/artists"
        top_artists_params = {'limit': length, 'time_range': time_range}
        top_artists_response = requests.get(top_artists_url, headers=headers, params=top_artists_params)
        top_artists_response.raise_for_status()
        top_artists = top_artists_response.json().get('items', [])

        # Fetch user's top tracks
        top_tracks_url = "https://api.spotify.com/v1/me/top/tracks"
        top_tracks_params = {'limit': length, 'time_range': time_range}
        top_tracks_response = requests.get(top_tracks_url, headers=headers, params=top_tracks_params)
        top_tracks_response.raise_for_status()
        top_tracks = top_tracks_response.json().get('items', [])

        # Group top genres
        genres = []
        for artist in top_artists:
            genres.extend(artist.get('genres', []))
        genre_counts = Counter(genres)
        top_genres = genre_counts.most_common(5)
        top_genres_list = [{'name': genre, 'count': count} for genre, count in top_genres]

        # Determine listening personality (placeholder logic)
        listening_personality = "Adventurer"
        personality_description = "You love discovering new music and exploring diverse genres."

    except requests.RequestException as e:
        logger.error(f"Failed to fetch data from Spotify API: {e}")
        messages.error(request, "Failed to retrieve your data from Spotify.")
        return redirect('logout')

    # Calculate total minutes listened
    total_minutes = sum(track['duration_ms'] for track in top_tracks) // (1000 * 60)

    context = {
        'user_info': user_info,
        'top_artists': top_artists,
        'top_tracks': top_tracks,
        'top_genres': top_genres_list,
        'listening_personality': listening_personality,
        'personality_description': personality_description,
        'time_range': time_range,
        'time_range_label': time_range_label,
        'total_minutes': total_minutes,
        'length': length,
    }

    return render(request, 'wrapped/home.html', context)

# Logout View
def logout_view(request):
    logger.debug("Entered logout_view")
    # Logs the user out and clears the session
    request.session.flush()  # Clear session data
    request.session.create()  # Regenerate session key
    messages.success(request, "You have been logged out.")
    return redirect('prelogin')

# views.py

from django.http import JsonResponse

@spotify_login_required
def wrapped_page(request):
    access_token = request.session.get('access_token')
    wrapped_id = request.GET.get('wrapped_id', None)

    headers = {'Authorization': f'Bearer {access_token}'}
    time_range = request.GET.get('time_range', 'medium_term')
    length = int(request.GET.get('length', 10))

    if wrapped_id:
        # Handle saved Wrapped case
        spotify_user = SpotifyUser.objects.get(spotify_id=request.session['user_info']['id'])
        wrapped = get_object_or_404(WrappedData, id=wrapped_id, user=spotify_user)
        top_artists = [wa.artist for wa in wrapped.wrappedartist_set.all()]
        top_tracks = [wt.track for wt in wrapped.wrappedtrack_set.all()]
        context = {
            'top_artists': top_artists,
            'top_tracks': top_tracks,
            'top_genres': wrapped.top_genres.all(),
            'listening_personality': wrapped.listening_personality,
            'personality_description': wrapped.personality_description,
            'total_minutes': wrapped.total_minutes,
            'wrapped_id': wrapped_id,
            'user_info': request.session.get('user_info'),
        }
        return render(request, 'wrapped/wrapped_page.html', context)

    try:
        # Fetch top artists
        top_artists_url = "https://api.spotify.com/v1/me/top/artists"
        top_artists_response = requests.get(top_artists_url, headers=headers, params={'limit': length, 'time_range': time_range})
        top_artists_response.raise_for_status()
        top_artists_data = top_artists_response.json().get('items', [])

        # Fetch top tracks
        top_tracks_url = "https://api.spotify.com/v1/me/top/tracks"
        top_tracks_response = requests.get(top_tracks_url, headers=headers, params={'limit': length, 'time_range': time_range})
        top_tracks_response.raise_for_status()
        top_tracks_data = top_tracks_response.json().get('items', [])

        # Prepare top artists and tracks data
        top_artists = [
            {
                'name': artist.get('name'),
                'spotify_id': artist.get('id'),
                'profile_image_url': artist['images'][0]['url'] if artist.get('images') else None
            }
            for artist in top_artists_data
        ]

        top_tracks = [
            {
                'name': track.get('name'),
                'spotify_id': track.get('id'),
                'album_image_url': track['album']['images'][0]['url'] if track['album'].get('images') else None,
                'artists': [{'name': artist.get('name')} for artist in track.get('artists', [])]
            }
            for track in top_tracks_data
        ]

        # Calculate genres
        genres = [genre for artist in top_artists_data for genre in artist.get('genres', [])]
        top_genres = Counter(genres).most_common(5)

        # Listening personality placeholder
        listening_personality = "Adventurer"
        personality_description = "You love discovering new music."

        # Save data into WrappedData model
        spotify_user, _ = SpotifyUser.objects.get_or_create(spotify_id=request.session['user_info']['id'])
        wrapped = WrappedData.objects.create(user=spotify_user, time_range=time_range, length=length)

        # Save top artists, tracks, and genres in DB
        for index, artist_data in enumerate(top_artists):
            artist, _ = Artist.objects.get_or_create(spotify_id=artist_data['spotify_id'], defaults=artist_data)
            WrappedArtist.objects.create(wrapped=wrapped, artist=artist, order=index)

        for index, track_data in enumerate(top_tracks):
            track, _ = Track.objects.get_or_create(spotify_id=track_data['spotify_id'], defaults=track_data)
            WrappedTrack.objects.create(wrapped=wrapped, track=track, order=index)

        wrapped.top_genres.set([Genre.objects.get_or_create(name=genre[0])[0] for genre in top_genres])

        context = {
            'top_artists': top_artists,
            'top_tracks': top_tracks,
            'top_genres': top_genres,
            'listening_personality': listening_personality,
            'personality_description': personality_description,
            'total_minutes': sum(track.get('duration_ms', 0) for track in top_tracks_data) // 60000,
            'user_info': request.session.get('user_info'),
        }
        return render(request, 'wrapped/wrapped_page.html', context)
    except requests.RequestException as e:
        logger.error(f"Error fetching data: {e}")
        messages.error(request, "Unable to fetch Spotify data.")
        return redirect('home')


@spotify_login_required
@spotify_login_required
def previous_wrap(request):
    spotify_user = SpotifyUser.objects.get(spotify_id=request.session['user_info']['id'])
    wrapped_data_list = (
        spotify_user.wrapped_data.prefetch_related(
            'top_artists', 'top_tracks', 'top_genres'
        )
        .order_by('-created_at')
    )

    context = {
        'wrapped_data_list': wrapped_data_list,
    }

    return render(request, 'wrapped/previous_wrap.html', context)


# Delete Account View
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
    logger.debug("Rendering delete_account page.")
    return render(request, 'wrapped/delete_account.html')

# Contact Us View
def contact(request):
    """
    Display the Contact Us page.
    """
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            message = form.cleaned_data['message']

            # Send email
            send_mail(
                subject="New Feedback from Spotify Wrapped User",
                message=f"From: {email}\n\nMessage:\n{message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=['your_email@example.com'],  # Replace with your email
            )

            messages.success(request, "Your message has been sent. Thank you for your feedback!")
            return redirect('home')  # Redirect to the home page
    else:
        form = FeedbackForm()

    return render(request, 'wrapped/contact.html', {'form': form})

from django.views.decorators.http import require_POST
from django.http import JsonResponse
import json

@spotify_login_required
@require_POST
def save_wrapped(request):
    logger.debug("Received POST request for saving Wrapped data.")
    logger.debug(f"Session data: {request.session.items()}")

    spotify_user_id = request.session.get('spotify_user_id')
    if not spotify_user_id:
        logger.error("Spotify user ID not found in session.")
        return JsonResponse({'error': 'User session expired or not found.'}, status=401)

    try:
        spotify_user = SpotifyUser.objects.get(id=spotify_user_id)
        logger.debug(f"Retrieved SpotifyUser instance: {spotify_user}")

        # Parse the JSON data from the request body
        data = json.loads(request.body)
        logger.debug(f"Parsed request body data: {data}")

        # Create a new WrappedData instance
        wrapped = WrappedData.objects.create(
            user=spotify_user,
            total_minutes=data.get('total_minutes', 0),
            listening_personality=data.get('listening_personality', ''),
            personality_description=data.get('personality_description', ''),
            time_range=data.get('time_range', ''),
            length=data.get('length', 10),
        )
        logger.debug(f"Created WrappedData instance: {wrapped}")

        # Handle Top Genres
        for genre_data in data.get('top_genres', []):
            genre, created = Genre.objects.get_or_create(name=genre_data.get('name'))
            wrapped.top_genres.add(genre)
            logger.debug(f"Added genre: {genre.name}, created: {created}")

        # Handle Top Artists
        for artist_data in data.get('top_artists', []):
            artist, created = Artist.objects.get_or_create(name=artist_data.get('name'))
            wrapped.top_artists.add(artist)
            logger.debug(f"Added artist: {artist.name}, created: {created}")

        # Handle Top Tracks
        for track_data in data.get('top_tracks', []):
            artist_name = track_data.get('artists', [{}])[0].get('name', 'Unknown Artist')
            album_image_url = track_data.get('album_image_url', None)  # Get the album image URL
            logger.debug(f"Processing track: {track_data.get('name')} by artist: {artist_name}")

            artist, created = Artist.objects.get_or_create(name=artist_name)
            logger.debug(f"Retrieved/created artist: {artist.name}, created: {created}")

            track, created = Track.objects.get_or_create(
                name=track_data.get('name'),
                artist=artist,
                defaults={'album_image_url': album_image_url}  # Set album image URL if creating
            )
            if not created and track.album_image_url != album_image_url:
                track.album_image_url = album_image_url
                track.save()
                logger.debug(f"Updated album image URL for track: {track.name}")

            wrapped.top_tracks.add(track)
            logger.debug(f"Added track: {track.name} to WrappedData.")

        # Save the WrappedData instance
        wrapped.save()
        logger.debug("WrappedData saved successfully.")

        return JsonResponse({'message': 'Wrapped saved successfully.'}, status=200)
    except Exception as e:
        logger.error(f"Error saving Wrapped data: {e}")
        return JsonResponse({'error': 'Failed to save Wrapped data.'}, status=500)

@spotify_login_required
def profile(request):
    logger.debug("Entered profile view")
    user_info = request.session.get('user_info')
    logger.debug(f"user_info from session: {user_info}")

    if not user_info:
        logger.error("User info not found in session.")
        messages.error(request, "Your session has expired. Please log in again.")
        return redirect('logout')

    try:
        spotify_user = SpotifyUser.objects.get(spotify_id=user_info['id'])
        wrapped_data_list = spotify_user.wrapped_data.all().order_by('-created_at')

        context = {
            'user_data': spotify_user,
            'wrapped_data_list': wrapped_data_list,
        }
        return render(request, 'wrapped/profile.html', context)
    except SpotifyUser.DoesNotExist:
        logger.error("Spotify user not found in the database.")
        messages.error(request, "User not found. Please log in again.")
        return redirect('logout')

def call_together_api(prompt):
    """
    Calls the Together API with the given prompt and returns the response.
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
def delete_wrapped(request, wrapped_id):
    try:
        wrapped = WrappedData.objects.get(id=wrapped_id, user__spotify_id=request.session['user_info']['id'])
        if request.method == 'POST':
            wrapped.delete()
            messages.success(request, 'Wrapped deleted successfully.')
    except WrappedData.DoesNotExist:
        messages.error(request, 'Wrapped not found.')
    return redirect('profile')
