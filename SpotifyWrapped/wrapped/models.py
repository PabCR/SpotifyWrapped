from django.db import models

class SpotifyUser(models.Model):
    spotify_id = models.CharField(max_length=255, unique=True)
    display_name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    profile_image_url = models.URLField(null=True, blank=True)
    country = models.CharField(max_length=10, null=True, blank=True)
    followers = models.IntegerField(default=0)

    def __str__(self):
        return self.display_name or self.spotify_id