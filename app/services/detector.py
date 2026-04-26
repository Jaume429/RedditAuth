from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field

from app.config import Settings
from app.models import Opportunity, SeenPost, utc_now_iso
from app.services.gemini_client import GeminiClient
from app.services.reddit_client import RedditClient
from app.storage import (
    ensure_data_files,
    load_opportunities,
    load_seen_posts,
    prune_opportunities,
    prune_seen_posts,
    save_opportunities,
    save_seen_posts,
)

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class DashboardState:
    opportunities: list[Opportunity] = field(default_factory=list)
    last_refresh: str | None = None
    last_error: str | None = None
    refresh_in_progress: bool = False


class OpportunityDetector:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.reddit = RedditClient(settings)
        self.gemini = GeminiClient(settings)
        self.lock = asyncio.Lock()
        self.state = DashboardState()

        ensure_data_files(settings.seen_posts_path, settings.opportunities_path)
        self.state.opportunities = load_opportunities(settings.opportunities_path)

    async def refresh(self) -> None:
        async with self.lock:
            self.state.refresh_in_progress = True
            self.state.last_error = None
            try:
                seen_posts = prune_seen_posts(
                    load_seen_posts(self.settings.seen_posts_path),
                    self.settings.seen_posts_retention_days,
                )
                opportunities = prune_opportunities(
                    load_opportunities(self.settings.opportunities_path),
                    self.settings.opportunities_retention_days,
                )
                existing_ids = {item.post_id for item in opportunities}

                latest_posts = await asyncio.to_thread(self.reddit.fetch_latest_posts)
                new_posts = [post for post in latest_posts if post.id not in seen_posts]

                for post in new_posts:
                    try:
                        result = await self.gemini.classify_post(post)
                    except Exception as exc:  # noqa: BLE001
                        logger.exception("Failed to classify post %s", post.id)
                        self.state.last_error = f"Classification error: {exc}"
                        continue

                    if result.is_opportunity and post.id not in existing_ids:
                        opportunities.append(
                            Opportunity(
                                post_id=post.id,
                                subreddit=post.subreddit,
                                title=post.title,
                                reason=result.reason,
                                suggested_angle=result.suggested_angle,
                                permalink=post.permalink,
                                created_utc=post.created_utc,
                                detected_at=utc_now_iso(),
                            )
                        )
                        existing_ids.add(post.id)

                    seen_posts[post.id] = SeenPost(post_id=post.id, seen_at=utc_now_iso())

                opportunities.sort(key=lambda item: item.detected_at, reverse=True)
                save_seen_posts(self.settings.seen_posts_path, seen_posts)
                save_opportunities(self.settings.opportunities_path, opportunities)

                self.state.opportunities = opportunities
                self.state.last_refresh = utc_now_iso()
            except Exception as exc:  # noqa: BLE001
                logger.exception("Refresh failed")
                self.state.last_error = str(exc)
            finally:
                self.state.refresh_in_progress = False

    async def run_scheduler(self) -> None:
        while True:
            await asyncio.sleep(self.settings.refresh_interval_seconds)
            await self.refresh()
