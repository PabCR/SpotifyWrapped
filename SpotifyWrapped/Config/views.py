from django.shortcuts import render
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/wrapped/templates/home.html')