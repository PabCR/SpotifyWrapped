# wrapped_app/models.py

from django.db import models
from django.utils import timezone

class SpotifyUser(models.Model):
    """
    Represents a Spotify user in the application.

    Attributes:
        spotify_id (str): Unique Spotify ID for the user.
        display_name (str): The display name of the user on Spotify (optional).
        email (str): The user's email address (optional).
        profile_image_url (str): URL to the user's profile image (optional).
        country (str): The user's country code (optional).
        followers (int): The number of followers the user has.
    """
    spotify_id = models.CharField(max_length=255, unique=True)
    display_name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    profile_image_url = models.URLField(null=True, blank=True)
    country = models.CharField(max_length=10, null=True, blank=True)
    followers = models.IntegerField(default=0)

    def __str__(self):
        """
        Returns:
            str: The display name or Spotify ID of the user.
        """
        return self.display_name or self.spotify_id

class Genre(models.Model):
    """
    Represents a music genre.

    Attributes:
        name (str): The name of the genre.
    """
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        """
        Returns:
            str: The name of the genre.
        """
        return self.name

class Artist(models.Model):
    """
    Represents a music artist.

    Attributes:
        name (str): The name of the artist.
        profile_image_url (str): URL to the artist's profile image (optional).
    """
    name = models.CharField(max_length=255, unique=True)
    profile_image_url = models.URLField(null=True, blank=True)  # Save artist's profile image

    def __str__(self):
        """
        Returns:
            str: The name of the artist.
        """
        return self.name

class Track(models.Model):
    """
    Represents a music track.

    Attributes:
        name (str): The name of the track.
        artists (ManyToManyField): A relationship to the artists who created the track.
        album_image_url (str): URL to the album cover image (optional).
    """
    name = models.CharField(max_length=255)
    artists = models.ManyToManyField(Artist)  # Define ManyToMany relationship
    album_image_url = models.URLField(null=True, blank=True)


    def __str__(self):
        """
        Returns:
            str: The track's name and its artists.
        """
        return f"{self.name} by {', '.join(artist.name for artist in self.artists.all())}"

class WrappedData(models.Model):
    """
    Represents a user's Spotify Wrapped data.

    Attributes:
        user (ForeignKey): The Spotify user associated with this data.
        total_minutes (int): Total minutes listened during the time range.
        top_genres (ManyToManyField): The top genres of the user.
        top_artists (ManyToManyField): The top artists of the user.
        top_tracks (ManyToManyField): The top tracks of the user.
        listening_personality (str): The user's listening personality type.
        personality_description (str): A description of the listening personality (optional).
        time_range (str): The time range for the data (e.g., 'short_term', 'medium_term').
        length (int): The number of top items included.
        created_at (DateTimeField): The timestamp when the wrapped data was created.
        album_image_url (str): URL to the album cover image for the top track (optional).
    """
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
        """
        Returns:
            str: A summary of the Wrapped Data object.
        """
        return f"Wrapped Data {self.id} for {self.user.display_name or self.user.spotify_id} on {self.created_at.date()}"
