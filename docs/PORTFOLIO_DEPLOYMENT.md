# Vercel Deployment Guide (Portfolio Focus)

This guide summarizes the minimal steps needed to host the Django project on Vercel when you primarily
want a polished portfolio demo rather than a hardened production rollout.

## 1. Code Preparation (Already Complete)

The following files have been created/updated for Vercel deployment:

1. **`api/index.py`** - WSGI entry point for Vercel's serverless Python runtime
2. **`vercel.json`** - Vercel configuration for build and routing
3. **`SpotifyWrapped/Config/settings.py`** - Updated with WhiteNoise middleware, static file configuration, and production settings

To collect static files locally (optional for testing):
```bash
python manage.py collectstatic
```

## 2. Configure Environment Variables

Set the following variables in the Vercel dashboard (Project Settings → Environment Variables) or by
using the CLI (`vercel env add`):

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS=.vercel.app`
- `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REDIRECT_URI`
- `DEFAULT_FROM_EMAIL`
- `OPEN_AI_KEY` (optional)
- `DATABASE_URL` pointing to a managed Postgres service (Neon, Supabase, Render, etc.)

## 3. Deploy via GitHub Integration

### Option A: Vercel Dashboard (Recommended)

1. **Go to [vercel.com](https://vercel.com)** and sign in with your GitHub account
2. **Click "New Project"**
3. **Import your GitHub repository** (`PabCR/SpotifyWrapped`)
4. **Configure the project:**
   - Framework Preset: **Other**
   - Root Directory: **Leave as root** (`.`)
   - Build Command: **Leave empty** (Vercel will auto-detect)
   - Output Directory: **Leave empty**
5. **Click "Deploy"** and wait for build to complete
6. **Your app will be live** at `https://<project>.vercel.app`

### Option B: Vercel CLI (Alternative)

1. Install and authenticate:
   ```bash
   npm install -g vercel
   vercel login
   ```

2. From the repository root run:
   ```bash
   vercel --prod
   ```

3. After the build completes, visit the generated `https://<project>.vercel.app/` URL and ensure the
   Spotify callback URL in your Spotify developer dashboard matches
   `https://<project>.vercel.app/callback/`.

## 4. Database Setup (SQLite Demo)

For this demo deployment, we're using SQLite which is included with Django. No additional database setup is required.

**Note:** SQLite data will not persist between deployments since Vercel uses serverless functions. For production use, consider upgrading to PostgreSQL with a managed service like Neon or Supabase.

## 5. Automatic Deployments

Once connected to GitHub, Vercel will automatically deploy when you:
- Push to your main branch
- Merge pull requests to main

**Note:** This setup is configured for main branch only deployments as requested.

## 6. Portfolio Polish Checklist

- ✅ Confirm static assets (CSS/JS/images) load with `DEBUG=False`.
- ✅ Walk through the login flow end to end.
- ✅ Save a wrap and reload `/previous_wrap/` to verify persistence.
- ✅ Send a test message from `/contact/`; switch the email backend if you want real delivery.
- ✅ Add screenshots or a Loom recording of the flow to your portfolio site for quick viewing.

Once these items are complete, you have a reliable Vercel deployment suitable for demos and recruiting
conversations without the overhead of a production-grade infrastructure.
