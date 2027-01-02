"""Render every screen with invented sample data, for before and after pictures.

Usage: python preview/render.py --root <project root> --out <folder>
Nothing here runs on the live site. The data is made up.
"""
import argparse
import base64
import datetime
import os
import pathlib
import shutil
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--root", required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()

root = pathlib.Path(args.root).resolve()
out = pathlib.Path(args.out).resolve()
out.mkdir(parents=True, exist_ok=True)
os.chdir(root)
sys.path.insert(0, str(root))
os.environ["DJANGO_SETTINGS_MODULE"] = "SpotifyWrapped.Config.settings"
os.environ["DJANGO_DEBUG"] = "true"

import django  # noqa: E402

django.setup()

from django.template.loader import render_to_string  # noqa: E402
from django.test import RequestFactory  # noqa: E402


def picture(label, start, end):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{start}"/><stop offset="1" stop-color="{end}"/>'
        '</linearGradient></defs><rect width="300" height="300" fill="url(#g)"/>'
        f'<text x="150" y="175" font-family="Arial" font-size="90" fill="#ffffff" text-anchor="middle">{label}</text></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


class Many:
    """Stands in for a saved list on a database row."""

    def __init__(self, items):
        self.items = items

    def all(self):
        return self.items

    def first(self):
        return self.items[0] if self.items else None


class Row:
    def __init__(self, **fields):
        self.__dict__.update(fields)


PALETTE = [("#7b2ff7", "#f107a3"), ("#0061ff", "#60efff"), ("#ff930f", "#fff95b"), ("#11998e", "#38ef7d"), ("#cb2d3e", "#ef473a")]
ARTISTS = ["Paper Lanterns", "Northbound Static", "Velvet Harbor", "The Quiet Arcade", "Marigold Run"]
GENRES = [["indie pop", "dream pop"], ["post-rock"], ["neo soul", "r&b"], ["synthwave"], ["folk", "americana"]]
TRACKS = ["Streetlight Summer", "Glass Ocean", "Low Tide Letters", "Second Sunrise", "Borrowed Maps"]
PICS = [picture(name[0], *PALETTE[i]) for i, name in enumerate(ARTISTS)]

home_context = {
    "user_info": {"display_name": "Sample Listener"},
    "time_range_label": "last 6 months",
    "time_range": "medium_term",
    "length": 5,
    "top_artists": [{"name": a, "images": [{"url": PICS[i]}], "genres": GENRES[i]} for i, a in enumerate(ARTISTS)],
    "top_tracks": [
        {"name": t, "album": {"images": [{"url": PICS[-1 - i]}]}, "artists": [{"name": ARTISTS[i]}]}
        for i, t in enumerate(TRACKS)
    ],
}

wrapped_context = {
    "top_artists": [{"name": a, "profile_image_url": PICS[i]} for i, a in enumerate(ARTISTS)],
    "top_tracks": [
        {"name": t, "album_image_url": PICS[-1 - i], "artists": Many([{"name": ARTISTS[i], "profile_image_url": PICS[i]}])}
        for i, t in enumerate(TRACKS)
    ],
    "top_genres": [{"name": g} for g in ["indie pop", "dream pop", "neo soul", "synthwave", "folk"]],
    "listening_personality": "You chase warm melodies and late-night drives.",
    "personality_description": "Five songs, zero skips. Your queue has better taste than most playlists.",
    "time_range": "medium_term",
    "time_range_label": "last 6 months",
    "length": 5,
    "total_minutes": 18,
}

saved_artist = Row(name=ARTISTS[0], tracks=Many([Row(album_image_url=PICS[0])]))
saved = [
    Row(
        id=number,
        created_at=datetime.datetime(2026, 12, day, 18, 30),
        time_range="medium_term",
        listening_personality="You chase warm melodies and late-night drives.",
        personality_description="Five songs, zero skips.",
        total_minutes=1234 * number,
        top_genres=Many([Row(name="indie pop"), Row(name="dream pop")]),
        top_artists=Many([Row(name=a) for a in ARTISTS[:3]]),
        top_tracks=Many([Row(name=t, artist=saved_artist) for t in TRACKS[:3]]),
    )
    for number, day in ((1, 3), (2, 17))
]

profile_context = {
    "user_data": {
        "profile_image_url": PICS[1],
        "display_name": "Sample Listener",
        "spotify_id": "sample",
        "email": "listener@example.com",
        "country": "US",
        "followers": 1234,
    },
    "wrapped_data_list": saved,
}

SCREENS = {
    "prelogin": {},
    "contact": {},
    "home": home_context,
    "wrapped_page": wrapped_context,
    "profile": profile_context,
    "previous_wrap": {"wrapped_data_list": saved},
    "delete_account": {},
}

REDUCE_QUERY = "window.matchMedia('(prefers-reduced-motion: reduce)').matches"
request = RequestFactory().get("/")
for name, context in SCREENS.items():
    html = render_to_string(f"wrapped/{name}.html", context, request=request)
    (out / f"{name}.html").write_text(html, encoding="utf-8")
    # The same page as a visitor with Reduce Motion on would get it.
    reduced = html.replace("@media (prefers-reduced-motion: reduce)", "@media all").replace(REDUCE_QUERY, "true")
    (out / f"{name}-reduced.html").write_text(reduced, encoding="utf-8")
    print("rendered", name, len(html))

images = root / "SpotifyWrapped" / "wrapped" / "images"
target = out.parent / "static" / "wrapped" / "images"
target.mkdir(parents=True, exist_ok=True)
for image in images.glob("*"):
    shutil.copy(image, target / image.name)
