from django.shortcuts import render
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')

def wrapped_page(request):
    return render(request, 'SpotifyWrapped/wrapped_page.html')