# Daily AI + Finance + Geopolitics Podcast — Full Pipeline

Fully automated. Every morning: news collected → Hinglish podcast script written →
audio generated → waveform video created → uploaded to YouTube → Spotify RSS updated
→ email sent. All free.

---

## What goes where

| Component | Where it runs | What it does |
|-----------|--------------|-------------|
| `DailyAIFinancePodcast.gs` | Google Apps Script | Collects news, generates script + audio, saves to Drive, triggers GitHub |
| `.github/workflows/podcast.yml` | GitHub Actions | Creates waveform video, uploads to YouTube, updates RSS |
| `scripts/upload_youtube.py` | GitHub Actions | Uploads MP4 to YouTube via API |
| `scripts/update_rss.py` | GitHub Actions | Appends new episode to podcast-feed.xml |
| `podcast-feed.xml` | GitHub Pages | Spotify RSS feed (register once, auto-updates daily) |
| `episodes/` | GitHub Pages | MP3 files served to Spotify |

---

## One-time setup (do this in order)

### Step 1 — GitHub repo

1. Create a new public GitHub repo (e.g. `daily-podcast`)
2. Upload all files from this folder into it
3. Go to repo **Settings → Pages → Source → Deploy from branch → main → / (root)**
4. Your RSS feed will be live at:
   `https://YOUR-USERNAME.github.io/daily-podcast/podcast-feed.xml`
5. Edit `podcast-feed.xml` and replace `YOUR-USERNAME` and `YOUR-REPO` with your real values

### Step 2 — YouTube OAuth credentials (do this once in your browser)

You need three values: `client_id`, `client_secret`, `refresh_token`.

1. Go to https://console.cloud.google.com
2. Create a new project → Enable **YouTube Data API v3**
3. Go to **APIs & Services → Credentials → Create Credentials → OAuth 2.0 Client ID**
   - Application type: **Desktop app**
   - Download the JSON file
4. Run this in your terminal to get your refresh token:
   ```bash
   pip install google-auth-oauthlib
   python -c "
   from google_auth_oauthlib.flow import InstalledAppFlow
   flow = InstalledAppFlow.from_client_secrets_file(
       'YOUR_DOWNLOADED_JSON.json',
       ['https://www.googleapis.com/auth/youtube.upload']
   )
   creds = flow.run_local_server(port=0)
   print('REFRESH TOKEN:', creds.refresh_token)
   "
   ```
5. Save the `client_id`, `client_secret`, and `refresh_token` values

### Step 3 — GitHub Secrets

In your GitHub repo: **Settings → Secrets and variables → Actions → New repository secret**

Add these four secrets:

| Secret name | Value |
|-------------|-------|
| `YOUTUBE_CLIENT_ID` | from step 2 |
| `YOUTUBE_CLIENT_SECRET` | from step 2 |
| `YOUTUBE_REFRESH_TOKEN` | from step 2 |
| `GH_PAT` | GitHub Personal Access Token — generate at github.com/settings/tokens with `repo` and `workflow` scopes |

### Step 4 — GitHub Personal Access Token for Apps Script

1. Go to github.com/settings/tokens → Generate new token (classic)
2. Give it `repo` and `workflow` scopes
3. Copy the token

### Step 5 — Apps Script

1. Open your Apps Script project at script.google.com
2. Replace all code with the contents of `DailyAIFinancePodcast.gs`
3. Gear icon → Project Settings → Script Properties → Add:

| Property | Value |
|----------|-------|
| `GEMINI_API_KEY` | your Gemini key from aistudio.google.com |
| `GITHUB_TOKEN` | the PAT from step 4 |
| `GITHUB_REPO` | e.g. `roshanbarik/daily-podcast` |

4. Set Time Zone to **Kolkata**
5. Select `main` → Run → approve all permissions (Gmail, Drive, external requests)
6. Triggers → Add Trigger → `main` → Time-driven → Day timer → 9am to 10am

### Step 6 — Register with Spotify (one time only)

1. Go to https://podcasters.spotify.com
2. Sign in → **Add your existing podcast**
3. Paste your RSS feed URL:
   `https://YOUR-USERNAME.github.io/daily-podcast/podcast-feed.xml`
4. Follow their verification steps
5. Done — Spotify will auto-pick up every new episode from the feed from now on

---

## Daily flow (fully automatic after setup)

```
9:00–9:30 AM IST
  Apps Script fires
    → Collects 60 headlines from 12 RSS feeds
    → Gemini writes Hinglish two-host script (~1700 words)
    → Gemini TTS generates two-voice audio
    → WAV saved to Google Drive
    → Email sent with Drive link + script
    → GitHub Actions triggered

~10 min later (GitHub Actions)
    → Downloads WAV from Drive
    → Converts to MP3 (for Spotify)
    → Creates waveform video with FFmpeg
    → Uploads video to YouTube (public)
    → Commits MP3 to episodes/ folder
    → Updates podcast-feed.xml
    → Spotify picks up new episode within the hour
```

---

## Troubleshooting

**Apps Script errors** → Check the execution log (clock icon → Executions)

**GitHub Actions errors** → Go to your repo → Actions tab → click the failed run

**YouTube quota** → YouTube Data API has a 10,000 unit daily quota. One upload costs ~1,600 units. You have room for 6 uploads/day on the free tier.

**Spotify not showing new episode** → RSS feeds can take 1–24 hours to propagate on Spotify. It's normal.

**Audio cuts short** → Gemini TTS has a length cap. If this happens, raise it with me and I'll split the script into two halves and stitch the audio.
