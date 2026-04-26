from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(slots=True)
class Settings:
    reddit_client_id: str = os.getenv("REDDIT_CLIENT_ID", "")
    reddit_client_secret: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    reddit_user_agent_env: str = os.getenv("REDDIT_USER_AGENT", "")
    reddit_username: str = os.getenv("REDDIT_USERNAME", "")
    reddit_app_id: str = os.getenv("REDDIT_APP_ID", "redditauth")
    app_version: str = os.getenv("APP_VERSION", "1.0.0")
    app_contact_email: str = os.getenv("APP_CONTACT_EMAIL", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = "gemini-2.0-flash"
    subreddits: list[str] = field(
        default_factory=lambda: [
            "SaaS",
            "SideProject",
            "Entrepreneur",
            "webdev",
            "VibeCoding",
            "ChatGPTCoding",
            "learnprogramming",
            "programming",
            "startups",
        ]
    )
    posts_per_subreddit: int = 10
    refresh_interval_seconds: int = 60 * 60 * 2
    seen_posts_retention_days: int = 30
    opportunities_retention_days: int = 30
    max_post_body_chars: int = 2000
    base_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent)

    @property
    def data_dir(self) -> Path:
        return self.base_dir / "data"

    @property
    def seen_posts_path(self) -> Path:
        return self.data_dir / "seen_posts.json"

    @property
    def opportunities_path(self) -> Path:
        return self.data_dir / "opportunities.json"

    @property
    def reddit_user_agent(self) -> str:
        if self.reddit_user_agent_env:
            return self.reddit_user_agent_env.strip()
        if self.reddit_username:
            return (
                f"web:{self.reddit_app_id}:{self.app_version} "
                f"(by /u/{self.reddit_username})"
            )
        return ""

    @property
    def has_reddit_api_credentials(self) -> bool:
        return all(
            [
                self.reddit_client_id,
                self.reddit_client_secret,
                self.reddit_user_agent,
            ]
        )

    def validate(self) -> None:
        missing = [
            name
            for name, value in {
                "REDDIT_CLIENT_ID": self.reddit_client_id,
                "REDDIT_CLIENT_SECRET": self.reddit_client_secret,
                "GEMINI_API_KEY": self.gemini_api_key,
                "REDDIT_USER_AGENT or REDDIT_USERNAME": (
                    self.reddit_user_agent_env or self.reddit_username
                ),
            }.items()
            if not value
        ]
        if missing:
            missing_list = ", ".join(missing)
            raise RuntimeError(f"Missing required environment variables: {missing_list}")
        self._validate_reddit_user_agent()

    def _validate_reddit_user_agent(self) -> None:
        user_agent = self.reddit_user_agent
        if user_agent.startswith("Mozilla/"):
            raise RuntimeError(
                "REDDIT_USER_AGENT must be unique and descriptive, not a browser UA."
            )

        pattern = r"^[^:]+:[^:]+:[^ ]+ \(by /u/[A-Za-z0-9_-]+\)$"
        if not re.match(pattern, user_agent):
            raise RuntimeError(
                "REDDIT_USER_AGENT must follow "
                "'<platform>:<app id>:<version> (by /u/<reddit username>)'."
            )


settings = Settings()
