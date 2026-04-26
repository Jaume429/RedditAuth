from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(slots=True)
class Settings:
    reddit_client_id: str = os.getenv("REDDIT_CLIENT_ID", "")
    reddit_client_secret: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    reddit_user_agent_env: str = os.getenv("REDDIT_USER_AGENT", "")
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
    posts_per_subreddit: int = 15
    refresh_interval_seconds: int = 60 * 60 * 2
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
        return self.reddit_user_agent_env or "Mozilla/5.0 (compatible; RedditOpportunityDetector/1.0)"

    @property
    def has_reddit_api_credentials(self) -> bool:
        return all(
            [
                self.reddit_client_id,
                self.reddit_client_secret,
                self.reddit_user_agent_env,
            ]
        )

    def validate(self) -> None:
        missing = [
            name
            for name, value in {
                "GEMINI_API_KEY": self.gemini_api_key,
            }.items()
            if not value
        ]
        if missing:
            missing_list = ", ".join(missing)
            raise RuntimeError(f"Missing required environment variables: {missing_list}")


settings = Settings()
