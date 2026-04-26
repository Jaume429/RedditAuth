from __future__ import annotations

import praw

from app.config import Settings
from app.models import RedditPost


class RedditClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = praw.Reddit(
            client_id=settings.reddit_client_id,
            client_secret=settings.reddit_client_secret,
            user_agent=settings.reddit_user_agent,
            check_for_async=False,
        )
        self.client.read_only = True

    def fetch_latest_posts(self) -> list[RedditPost]:
        posts: list[RedditPost] = []
        for subreddit_name in self.settings.subreddits:
            subreddit = self.client.subreddit(subreddit_name)
            for submission in subreddit.new(limit=self.settings.posts_per_subreddit):
                posts.append(
                    RedditPost(
                        id=submission.id,
                        subreddit=subreddit_name,
                        title=submission.title,
                        body=submission.selftext or "",
                        url=submission.url,
                        permalink=f"https://www.reddit.com{submission.permalink}",
                        author=str(submission.author) if submission.author else None,
                        created_utc=float(submission.created_utc),
                    )
                )
        return posts
