from django.shortcuts import render
from .services import get_user_top_data, generate_chatbot_response
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')

def spotify_chatbot(request):
    # Get top Spotify data
    top_data = get_user_top_data()
    
    # Generate a personalized response using OpenAI
    response = generate_chatbot_response(top_data)
    
    # Pass the response to the template
    return render(request, 'spotify_response.html', {'response': response})