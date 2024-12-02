from django.shortcuts import render
from .services import get_user_top_data, generate_chatbot_response
# views.py


def home(request):
    """
    Renders the home page of the Spotify Wrapped application.

    Args:
        request (HttpRequest): The HTTP request object.

    Returns:
        HttpResponse: The rendered home page template.
    """
    return render(request, 'SpotifyWrapped/home.html')

def spotify_wrapped(request):
    """
    Retrieves the user's top Spotify data and renders the Spotify Wrapped page.

    Args:
        request (HttpRequest): The HTTP request object.

    Returns:
        HttpResponse: The rendered template containing the user's top tracks and artists.
    """
    top_data = get_user_top_data()

    # Pass the data to the template
    return render(request, 'SpotifyWrapped/spotify_wrapped.html', {
        'tracks': top_data['tracks'],
        'artists': top_data['artists'],
    })

def spotify_chatbot(request):
    """
    Generates a personalized chatbot response based on the user's Spotify data 
    and renders it in the chatbot response template.

    Args:
        request (HttpRequest): The HTTP request object.

    Returns:
        HttpResponse: The rendered template containing the chatbot's response.
    """
    top_data = get_user_top_data()
    
    # Generate a personalized response using OpenAI
    response = generate_chatbot_response(top_data)
    
    # Pass the response to the template
    return render(request, 'spotify_response.html', {'response': response})