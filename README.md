# SpotifyWrapped Portfolio Project

A Django 5.1 application that recreates the familiar "Spotify Wrapped" experience for your portfolio.
It connects to the Spotify Web API via OAuth to pull a listener's profile, top artists, tracks, and
genres, then presents them with a polished wrap-up. Optional integrations are available for AI-powered
summaries and email feedback, but you can keep the setup lightweight for showcasing your work.

## Quick Links
- [Local development setup](#local-development-setup)
- [Environment configuration](#environment-configuration)
- [Running the app](#running-the-app)
- [Testing](#testing)
- [Deploying to Vercel (portfolio friendly)](#deploying-to-vercel-portfolio-friendly)
- [Project layout](#project-layout)
- [Additional resources](#additional-resources)

## Local Development Setup

1. **Create and activate a virtual environment** (Python 3.10+ recommended):
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies** from `requirements.txt`:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Create the SQLite database** (already configured) and apply migrations:
   ```bash
   python manage.py migrate
   ```

4. **(Optional) Create a superuser** so you can browse data through Django Admin:
   ```bash
   python manage.py createsuperuser
   ```

## Environment Configuration

Copy `.env.example` to `.env` at the repository root and fill in your secrets:

```bash
cp .env.example .env
```

At minimum you need:
```
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8000/callback/
DEFAULT_FROM_EMAIL=you@example.com
DJANGO_SECRET_KEY=generate_a_secure_key
DJANGO_DEBUG=True
```

Optional integrations:
- `OPEN_AI_KEY` and/or `TOGETHER_API_KEY` if you want to generate AI commentary.
- `DATABASE_URL` for a managed Postgres instance when you outgrow the default SQLite.

## Running the App

1. Start the development server:
   ```bash
   python manage.py runserver
   ```

2. Visit `http://127.0.0.1:8000/` and follow the login prompt. Spotify will redirect back to
   `/callback/` with an access token, which the app uses to load your personalized data.

3. Explore the navigation links:
   - `/profile/` – see your imported Spotify profile.
   - `/wrapped_page/` – view AI-enhanced highlights (requires optional API keys).
   - `/previous_wrap/` – browse previously saved wraps.
   - `/contact/` – send feedback emails using the `DEFAULT_FROM_EMAIL` you configured.

## Testing

Automated tests keep the project presentation-ready. Two options are available:

1. **Django test runner** (works out of the box):
   ```bash
   python manage.py test
   ```

2. **SwiftPM helper** (handy on macOS/Linux if you prefer a single entry point):
   ```bash
   swift run RunTests
   ```
   The Swift target defined in `Package.swift` simply shells out to `python manage.py test` so you can
   demonstrate automated checks without additional tooling.

## Deploying to Vercel (Portfolio Friendly)

Minimal changes are required to host the project on Vercel for demo purposes. A detailed walkthrough is
available in [`docs/PORTFOLIO_DEPLOYMENT.md`](docs/PORTFOLIO_DEPLOYMENT.md); the highlights are below:

1. Add `api/index.py` that exposes the Django WSGI app, and create a `vercel.json` routing file.
2. Enable WhiteNoise in `MIDDLEWARE`, set `STATIC_ROOT`, and run `python manage.py collectstatic` before
   deploying so static assets are served correctly.
3. Provision a remote Postgres database (Neon, Supabase, Render, etc.) because Vercel's filesystem is
   ephemeral. Set `DATABASE_URL` and `DJANGO_ALLOWED_HOSTS` in the Vercel dashboard.
4. Use the Vercel CLI (`npm i -g vercel`) to deploy from your local checkout. During `vercel deploy`
   make sure environment variables mirror your `.env` file.
5. Update your Spotify developer dashboard with the production callback URL
   (`https://<project>.vercel.app/callback/`) so OAuth completes successfully.

All of these steps are written with a portfolio showcase in mind—stick to the essentials and iterate only
if you want more production hardening.

## Project Layout

```
SpotifyWrapped/
├── README.md
├── Package.swift              # SwiftPM helper for running the Django test suite
├── Scripts/RunTests/main.swift
├── docs/PORTFOLIO_DEPLOYMENT.md
├── manage.py
├── requirements.txt
├── SpotifyWrapped/
│   ├── Config/                # Django project settings, URLs, and WSGI
│   └── wrapped/               # App containing templates, models, and views
└── .env.example               # Template for local environment variables
```

## Additional Resources

- [Spotify OAuth documentation](https://developer.spotify.com/documentation/web-api/tutorials/code-pkce-flow)
- [Django documentation](https://docs.djangoproject.com/en/5.1/)
- [Vercel Python deployment guide](https://vercel.com/docs/frameworks/python)

If you only have a few minutes to demo the project, follow the commands in the sections above and you’ll
have a working, portfolio-friendly deployment ready to show.
