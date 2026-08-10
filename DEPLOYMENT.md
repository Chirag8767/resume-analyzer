# Deploying Resume Analyzer Publicly

Two steps: get the code onto GitHub, then point a hosting platform at that
repo. Both are covered below. Render is the recommended option — free
tier, no credit card, and it just works with the `Procfile` already in
this project.

---

## 1. Push the project to GitHub

If you haven't set up git for this project yet:

```bash
cd resume_analyzer
git init
git add .
git commit -m "Resume Analyzer"
```

Create a new **empty** repository on GitHub (don't initialize it with a
README — you already have one):

1. Go to [github.com/new](https://github.com/new)
2. Name it (e.g. `resume-analyzer`), leave it public, click **Create repository**
3. GitHub will show you a remote URL like `https://github.com/<your-username>/resume-analyzer.git`

Connect and push:

```bash
git remote add origin https://github.com/<your-username>/resume-analyzer.git
git branch -M main
git push -u origin main
```

Refresh the GitHub page — your code should be there. The `.gitignore`
already excludes the SQLite database and `__pycache__`, so you're not
committing generated files or the local job cache.

**Double-check before pushing:** open `app.py` and confirm there's no
secret key or credential hardcoded in it. There shouldn't be — this
version reads `SECRET_KEY` from an environment variable — but it's worth
a quick look before anything goes to a public repo.

---

## 2. Deploy it somewhere public

### Option A: Render (recommended — free tier, easiest)

1. Go to [render.com](https://render.com) and sign up / log in with GitHub.
2. Click **New +** → **Web Service**.
3. Select your `resume-analyzer` GitHub repo.
4. Render will detect the `Procfile` automatically. Confirm these settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --workers 1 --threads 4 --timeout 60` (already in the Procfile)
5. Under **Environment Variables**, add:
   - `SECRET_KEY` → any long random string (e.g. generate one with `python -c "import secrets; print(secrets.token_hex(32))"`)
   - `FLASK_DEBUG` → `false`
6. Click **Create Web Service**. First deploy takes a few minutes.
7. Render gives you a public URL like `https://resume-analyzer-xxxx.onrender.com` — that's shareable immediately.

Free-tier note: Render's free web services spin down after inactivity and
take ~30–50 seconds to wake up on the next visit. That's normal, not a bug.

### Option B: Railway

1. Go to [railway.app](https://railway.app), sign up with GitHub.
2. **New Project** → **Deploy from GitHub repo** → select your repo.
3. Railway auto-detects Python and the `Procfile`.
4. In the service's **Variables** tab, add `SECRET_KEY` and `FLASK_DEBUG=false` as above.
5. Under **Settings → Networking**, click **Generate Domain** to get a public URL.

### Option C: PythonAnywhere (good if Render/Railway are blocked for you)

1. Sign up at [pythonanywhere.com](https://www.pythonanywhere.com) (free "Beginner" plan is enough).
2. Open a **Bash console** from the dashboard and clone your repo:
   ```bash
   git clone https://github.com/<your-username>/resume-analyzer.git
   cd resume-analyzer
   pip install --user -r requirements.txt
   ```
3. Go to the **Web** tab → **Add a new web app** → choose **Flask** → point it at `resume-analyzer/app.py`.
4. In the **Web** tab's WSGI configuration file, make sure it imports your `app` object from `app.py` (PythonAnywhere's wizard sets this up for you).
5. Add `SECRET_KEY` under the **Environment variables** section of the Web tab.
6. Click **Reload**. Your app is live at `<your-username>.pythonanywhere.com`.

---

## Things worth knowing before you share the link

- **One worker only.** The downloadable report feature stores generated
  reports in memory keyed by a random ID. That only works reliably with a
  single process — the `Procfile` is already set to `--workers 1` for this
  reason. If you scale to more workers later, swap `_REPORT_STORE` in
  `app.py` for a real store (Redis, a DB table, or a signed token that
  encodes the report data instead of a lookup key).
- **SQLite resets on redeploy on some platforms** (Render's free tier has
  an ephemeral filesystem). That's harmless here — `init_db()` just
  reseeds the job catalog from `data/jobs_seed.json` automatically, so
  there's nothing to lose.
- **5MB upload cap** is already set in `app.py`. Raise
  `MAX_CONTENT_LENGTH` if you expect bigger files.
- **Rate limiting isn't set up.** For a personal/portfolio link this is
  usually fine; if traffic picks up, consider `Flask-Limiter`.
