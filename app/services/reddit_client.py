from __future__ import annotations

import httpx
import praw
import xml.etree.ElementTree as ET
from html import unescape
from re import sub

from app.config import Settings
from app.models import RedditPost


class RedditClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.headers = {
            "User-Agent": settings.reddit_user_agent,
            "Accept": "application/json",
        }
        self.client = None
        if settings.has_reddit_api_credentials:
            self.client = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent=settings.reddit_user_agent,
                check_for_async=False,
            )
            self.client.read_only = True

    def fetch_latest_posts(self) -> list[RedditPost]:
        if self.client is not None:
            return self._fetch_with_praw()
        return self._fetch_public_feed()

    def _fetch_with_praw(self) -> list[RedditPost]:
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

    def _fetch_public_feed(self) -> list[RedditPost]:
        posts: list[RedditPost] = []
        with httpx.Client(timeout=20.0, headers=self.headers, follow_redirects=True) as client:
            for subreddit_name in self.settings.subreddits:
                response = client.get(
                    f"https://www.reddit.com/r/{subreddit_name}/new.rss",
                    params={"limit": self.settings.posts_per_subreddit},
                )
                response.raise_for_status()
                root = ET.fromstring(response.text)
                entries = root.findall("{http://www.w3.org/2005/Atom}entry")
                for entry in entries[: self.settings.posts_per_subreddit]:
                    post_id = self._extract_entry_text(entry, "id").rstrip("/").split("/")[-1]
                    permalink = self._extract_entry_text(entry, "link", attr="href")
                    if not post_id or not permalink:
                        continue

                    body_html = self._extract_entry_text(
                        entry,
                        "content",
                        namespace="{http://www.w3.org/2005/Atom}",
                    )
                    posts.append(
                        RedditPost(
                            id=post_id,
                            subreddit=subreddit_name,
                            title=self._extract_entry_text(entry, "title"),
                            body=self._clean_html(body_html),
                            url=permalink,
                            permalink=permalink,
                            author=self._extract_entry_text(entry, "author_name"),
                            created_utc=0.0,
                        )
                    )
        return posts

    @staticmethod
    def _extract_entry_text(
        entry: ET.Element,
        tag: str,
        namespace: str = "{http://www.w3.org/2005/Atom}",
        attr: str | None = None,
    ) -> str:
        element = entry.find(f"{namespace}{tag}")
        if element is None:
            author = entry.find(f"{namespace}author/{namespace}name")
            if tag == "author_name" and author is not None and author.text:
                return author.text
            return ""
        if attr:
            return element.attrib.get(attr, "")
        return element.text or ""

    @staticmethod
    def _clean_html(value: str) -> str:
        text = sub(r"<br\s*/?>", "\n", value, flags=0)
        text = sub(r"<[^>]+>", " ", text)
        text = unescape(text)
        text = sub(r"\s+", " ", text).strip()
        return text
