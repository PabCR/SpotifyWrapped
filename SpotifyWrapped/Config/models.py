# wrapped_app/models.py

from django.db import models
from django.utils import timezone

class SpotifyUser(models.Model):
    spotify_id = models.CharField(max_length=255, unique=True)
    display_name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    profile_image_url = models.URLField(null=True, blank=True)
    country = models.CharField(max_length=10, null=True, blank=True)
    followers = models.IntegerField(default=0)

    def __str__(self):
        return self.display_name or self.spotify_id

class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Artist(models.Model):
    name = models.CharField(max_length=255, unique=True)
    profile_image_url = models.URLField(null=True, blank=True)  # Save artist's profile image

    def __str__(self):
        return self.name

class Track(models.Model):
    name = models.CharField(max_length=255)
    artists = models.ManyToManyField(Artist)  # Define ManyToMany relationship
    album_image_url = models.URLField(null=True, blank=True)


    def __str__(self):
        return f"{self.name} by {', '.join(artist.name for artist in self.artists.all())}"

class WrappedData(models.Model):
    user = models.ForeignKey(SpotifyUser, on_delete=models.CASCADE, related_name='wrapped_data')
    total_minutes = models.IntegerField()
    top_genres = models.ManyToManyField(Genre, related_name='wrapped_genres')
    top_artists = models.ManyToManyField(Artist, related_name='wrapped_artists')
    top_tracks = models.ManyToManyField(Track, related_name='wrapped_tracks')
    listening_personality = models.CharField(max_length=255)
    personality_description = models.TextField(null=True, blank=True)
    time_range = models.CharField(max_length=50)
    length = models.IntegerField(default=10)  # Number of top items
    created_at = models.DateTimeField(default=timezone.now)
    album_image_url = models.URLField(default='black.png')

    def __str__(self):
        return f"Wrapped Data {self.id} for {self.user.display_name or self.user.spotify_id} on {self.created_at.date()}"
