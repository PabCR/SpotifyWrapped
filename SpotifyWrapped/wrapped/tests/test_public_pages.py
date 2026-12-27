"""Smoke tests for public-facing views."""

from django.test import TestCase
from django.urls import reverse


class PublicPageTests(TestCase):
    """Ensure anonymous visitors can reach the marketing pages."""

    def test_prelogin_page_renders(self):
        response = self.client.get(reverse("prelogin"))
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Spotify", response.content)

    def test_home_redirects_without_spotify_login(self):
        response = self.client.get(reverse("home"))
        self.assertRedirects(response, reverse("prelogin"))

    def test_callback_rejects_a_login_not_started_here(self):
        response = self.client.get(reverse("callback"), {"code": "x", "state": "y"})
        self.assertRedirects(response, reverse("prelogin"))
        self.assertNotIn("access_token", self.client.session)
