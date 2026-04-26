# Reddit Opportunity Detector

Read-only Reddit monitoring tool built with FastAPI, PRAW, and Gemini classification.

This project is designed as an external application that:

- Uses Reddit's OAuth API through PRAW in `read_only` mode
- Reads only public posts from a small allowlist of subreddits
- Never votes, comments, posts, messages users, or accesses private Reddit account data
- Uses a unique, descriptive Reddit `User-Agent`
- Stores only the minimum local data needed to avoid duplicate processing and review matches

## Compliance Summary

- Reddit access is performed through authenticated API requests, not browser scraping.
- The app requires `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, and a compliant `REDDIT_USER_AGENT`.
- The default `User-Agent` format enforced by the app is:
  `platform:app_id:version (by /u/reddit_username)`
- The app runs in read-only mode with PRAW.
- The app sends only public subreddit name, post title, and a truncated portion of self-post text to Gemini for classification.
- The app does not train any local AI models on Reddit content.
- Seen post IDs are retained for 30 days by default.
- Detected opportunities are retained for 30 days by default.
- The dashboard exposes a privacy policy at `/privacy`.

## What It Does

- Monitors a fixed list of public subreddits relevant to developer tooling
- Fetches recent new posts through Reddit's API
- Classifies posts as possible human follow-up opportunities
- Stores lightweight match records locally for review in a dashboard
- Refreshes on a controlled schedule every 2 hours by default

## Data Minimization

The app stores:

- Seen Reddit post IDs with timestamps, to prevent duplicate processing
- For matched posts only: post ID, subreddit, title, permalink, created time, detected time, classification reason, and suggested response angle

The app does not persist:

- Reddit access tokens
- Private Reddit account data
- Votes, subscriptions, messages, or mod actions
- Full post bodies in its local opportunity store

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

4. Fill in `.env`:

```env
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USERNAME=your_reddit_username
REDDIT_APP_ID=redditauth
APP_VERSION=1.0.0
REDDIT_USER_AGENT=web:redditauth:1.0.0 (by /u/your_reddit_username)
APP_CONTACT_EMAIL=you@example.com
GEMINI_API_KEY=your_gemini_api_key
```

5. Start the app:

```powershell
uvicorn app.main:app --reload
```

6. Open:

- Dashboard: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Privacy policy: [http://127.0.0.1:8000/privacy](http://127.0.0.1:8000/privacy)

## Notes For Reddit Review

- This app is intended for monitoring public discussions and surfacing possible posts for later manual review by the operator.
- Any eventual comment or outreach remains a separate, manual human action outside this app.
- No automated posting behavior is implemented in this repository.
- If a deployment is no longer needed, the local JSON files under `data/` can be deleted to remove retained records.

## Project Files

- [Privacy policy](./PRIVACY.md)
- [Reddit API compliance notes](./REDDIT_API_COMPLIANCE.md)
