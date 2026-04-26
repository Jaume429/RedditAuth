# Reddit API Compliance Notes

This document summarizes how the repository is intended to align with Reddit's external API expectations.

## Implementation choices

- Uses PRAW with OAuth credentials and `read_only = True`
- Requires a unique, descriptive `User-Agent`
- Limits scope to reading recent posts from a small, fixed list of public subreddits
- Does not implement posting, commenting, voting, messaging, moderation, or user impersonation
- Minimizes stored fields and applies default retention windows
- Exposes a privacy policy in the repository and at `/privacy`

## Repository safeguards

- The app validates `REDDIT_USER_AGENT` format at startup
- The app refuses browser-style `Mozilla/...` user agents
- The app truncates post body text before sending it to Gemini
- The app retains seen post IDs and detected opportunities for 30 days by default
- The app stores only lightweight opportunity metadata, not full Reddit post bodies

## Operational expectations

- The operator should use their real Reddit app credentials
- The operator should keep the configured `User-Agent` current with the deployed version
- The operator should provide a valid contact channel in `APP_CONTACT_EMAIL` or repository metadata
- Any actual comment on Reddit should be manual and should follow subreddit-specific rules

## Relevant official materials reviewed

- Reddit API documentation: [https://www.reddit.com/dev/api/](https://www.reddit.com/dev/api/)
- Reddit Data API Terms: [https://redditinc.com/policies/data-api-terms](https://redditinc.com/policies/data-api-terms)
- Reddit Developer Terms: [https://redditinc.com/policies/developer-terms](https://redditinc.com/policies/developer-terms)
- Reddit Developer Data Protection Addendum: [https://redditinc.com/policies/developer-dpa](https://redditinc.com/policies/developer-dpa)

## Important limitation

This repository can be made more review-friendly, but no codebase can guarantee approval. Reddit's decision will still depend on the stated use case in the application form, how you describe human review vs automation, and whether your operational use matches the repository.
