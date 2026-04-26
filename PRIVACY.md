# Privacy Policy

This application reads public Reddit posts from a fixed list of subreddits and displays possible matches in a private review dashboard.

## Data accessed

- Public subreddit names
- Public post titles
- Public self-post text when available
- Public permalinks
- Public timestamps

This application does not access private messages, subscriptions, votes, saved posts, hidden posts, or other private Reddit account data.

## Data use

- Recent public posts are fetched through Reddit's authenticated API using a read-only application account.
- A post's subreddit, title, and a truncated portion of its public self-post text may be sent to the configured Gemini API for classification.
- The application is used to identify posts that may deserve later human review.

## Data stored locally

- Seen post IDs with timestamps for duplicate prevention
- For detected matches only: post ID, subreddit, title, permalink, created timestamp, detected timestamp, classification reason, and suggested angle

Default retention:

- Seen post IDs: 30 days
- Detected opportunities: 30 days

## Data sharing

Reddit public content is shared only with:

- The app operator through the local dashboard
- The configured Gemini API provider for classification

This repository does not implement resale of Reddit data, automated reposting, automated voting, or automated direct messaging.

## Contact and deletion

The deployer/operator of this app is responsible for providing a valid contact channel in deployment configuration or repository metadata.

If local data needs to be removed, deleting the JSON files under `data/` removes retained records for that deployment.
