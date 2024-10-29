from django.shortcuts import render
from django.conf import settings
from django.contrib.auth.views import PasswordResetView

# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')