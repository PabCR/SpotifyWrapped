from django.shortcuts import render
from django.shortcuts import redirect
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')
