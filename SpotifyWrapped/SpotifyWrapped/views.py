from django.shortcuts import render
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')