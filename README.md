# Trend Radar India — free starter

A mobile-first web app with a FastAPI backend. It is designed to be deployed on a free hosting tier and opened from an iPhone browser.

## What works
- Mobile-friendly dashboard and manual scan button.
- India trending-search discovery via `pytrends` (unofficial; can be rate-limited or break).
- Optional YouTube India most-popular video discovery using a free YouTube Data API key.
- SQLite scan history stored by the backend.
- Instagram hashtag discovery links.

## Important limitations
Instagram does not provide unrestricted public search for every Reel or reliable public view-count access. This starter therefore does **not** claim to rank the highest-reach Instagram Reels. It provides Instagram discovery links and can be extended with permitted data providers. Trend age and momentum need repeated scans; one scan cannot establish that a topic has trended for a week. Free hosts may sleep, and their local filesystem/database may reset on redeploy or restart. A persistent free database may have separate quotas.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```
Open `http://127.0.0.1:8000`.

## Deploy free on Render
1. Create a GitHub repository and upload all files in this project.
2. Sign in to Render and create a **Web Service** from that repository.
3. Render detects `render.yaml`, or enter:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. Choose the free instance if offered. Wait for deployment.
5. Open the generated `https://...onrender.com` URL on your iPhone in Safari.
6. In Safari, use Share → Add to Home Screen.

Free hosting availability, sleep behavior and quotas can change. A free service may take time to wake after inactivity.

## Optional YouTube API key
1. Create a project in Google Cloud Console.
2. Enable YouTube Data API v3 and create an API key.
3. Add `YOUTUBE_API_KEY` as an environment variable in Render.
4. Redeploy. Without the key, Google Trends discovery still attempts to run.

Do not publish your API key in GitHub or in frontend JavaScript.
