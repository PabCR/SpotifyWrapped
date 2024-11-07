from django.shortcuts import render
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/prelogin.html')