# Reddit Opportunity Detector

A lightweight automated system that scans selected subreddits, uses Gemini Flash to classify relevant posts, and shows matching opportunities in a mobile-friendly dashboard.

## Stack

- Python 3.14
- FastAPI for the web app and API
- Reddit public RSS feeds for unauthenticated fetching, with optional PRAW fallback if Reddit blocks public requests
- Gemini Flash (`gemini-2.0-flash`) for post classification
- Jinja2 + plain CSS for a clean, minimal dashboard

## What It Does

- Monitors:
  - `r/SaaS`
  - `r/SideProject`
  - `r/Entrepreneur`
  - `r/webdev`
  - `r/VibeCoding`
  - `r/ChatGPTCoding`
  - `r/learnprogramming`
  - `r/programming`
  - `r/startups`
- Fetches the latest posts from each subreddit via Reddit API
- Tries to fetch the latest posts from each subreddit via Reddit's public RSS feeds
- Can fall back to Reddit API credentials if public unauthenticated requests are blocked
- Sends each unseen post to Gemini Flash with your opportunity-detection prompt
- Stores already-seen Reddit post IDs so the same post is not processed twice
- Persists detected opportunities to disk
- Runs an automatic refresh every 2 hours
- Exposes:
  - `/` for the dashboard
  - `/api/opportunities` for JSON output

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Create your environment file:

```powershell
Copy-Item .env.example .env
```

4. Fill in `.env` with:

```env
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=
GEMINI_API_KEY=your_gemini_api_key
```

5. Start the app:

```powershell
uvicorn app.main:app --reload
```

6. Open the dashboard:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

## Getting a Gemini API Key

1. Open [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).
2. Create an API key.
3. Paste it into `GEMINI_API_KEY` in your `.env` file.

## How Duplicate Tracking Works

- `data/seen_posts.json` stores every Reddit post ID that has already been processed
- `data/opportunities.json` stores the dashboard results
- These files are created automatically on first run

## Notes

- This app first tries to read public subreddit posts without Reddit API keys.
- In some environments Reddit blocks unauthenticated server-side requests with `403`, so the Reddit credentials are optional but recommended for reliable automation.
- The app performs one refresh immediately on startup, then every 2 hours after that.
- If Gemini or Reddit returns an error, the dashboard shows the latest error message.
- No login is required for the dashboard.
