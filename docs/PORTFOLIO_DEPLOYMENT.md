# Vercel Deployment Guide (Portfolio Focus)

This guide summarizes the minimal steps needed to host the Django project on Vercel when you primarily
want a polished portfolio demo rather than a hardened production rollout.

## 1. Prepare the Codebase

1. **Collect static files** with WhiteNoise so Vercel can serve them:
   - Add `"whitenoise.middleware.WhiteNoiseMiddleware"` near the top of the `MIDDLEWARE` list in
     `SpotifyWrapped/Config/settings.py` (right after `SecurityMiddleware`).
   - Define `STATIC_ROOT = BASE_DIR / "staticfiles"` and run:
     ```bash
     python manage.py collectstatic
     ```

2. **Expose the WSGI app to Vercel** by creating `api/index.py` with:
   ```python
   from SpotifyWrapped.Config.wsgi import application
   app = application
   ```

3. **Route all traffic to Django** by adding `vercel.json` to the project root:
   ```json
   {
     "builds": [{ "src": "api/index.py", "use": "@vercel/python" }],
     "routes": [{ "src": "/(.*)", "dest": "api/index.py" }]
   }
   ```

These are the only code changes required for a functional demo deployment.

## 2. Configure Environment Variables

Set the following variables in the Vercel dashboard (Project Settings → Environment Variables) or by
using the CLI (`vercel env add`):

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS=.vercel.app`
- `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REDIRECT_URI`
- `DEFAULT_FROM_EMAIL`
- `OPEN_AI_KEY` / `TOGETHER_API_KEY` (optional)
- `DATABASE_URL` pointing to a managed Postgres service (Neon, Supabase, Render, etc.)

## 3. Deploy via the Vercel CLI

1. Install and authenticate:
   ```bash
   npm install -g vercel
   vercel login
   ```

2. From the repository root run:
   ```bash
   vercel --prod
   ```
   The first run will prompt you to create a new project. Subsequent deploys can use `vercel --prod` for
   a one-command update.

3. After the build completes, visit the generated `https://<project>.vercel.app/` URL and ensure the
   Spotify callback URL in your Spotify developer dashboard matches
   `https://<project>.vercel.app/callback/`.

## 4. Run Migrations Against the Hosted Database

Because Vercel uses serverless functions without persistent storage, run migrations manually against your
managed database:

```bash
python manage.py migrate --database=default
```

You can execute this locally by temporarily pointing your `.env` to the production `DATABASE_URL` or by
running the command through a one-off management console provided by your database host.

## 5. Portfolio Polish Checklist

- ✅ Confirm static assets (CSS/JS/images) load with `DEBUG=False`.
- ✅ Walk through the login flow end to end.
- ✅ Save a wrap and reload `/previous_wrap/` to verify persistence.
- ✅ Send a test message from `/contact/`; switch the email backend if you want real delivery.
- ✅ Add screenshots or a Loom recording of the flow to your portfolio site for quick viewing.

Once these items are complete, you have a reliable Vercel deployment suitable for demos and recruiting
conversations without the overhead of a production-grade infrastructure.
