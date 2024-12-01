from django.shortcuts import render
from django.shortcuts import redirect
from together import Together
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')
