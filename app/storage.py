from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.models import Opportunity, SeenPost, utc_now_iso


def ensure_data_files(seen_path: Path, opportunities_path: Path) -> None:
    seen_path.parent.mkdir(parents=True, exist_ok=True)
    if not seen_path.exists():
        seen_path.write_text("[]", encoding="utf-8")
    if not opportunities_path.exists():
        opportunities_path.write_text("[]", encoding="utf-8")


def load_seen_posts(path: Path) -> dict[str, SeenPost]:
    items = json.loads(path.read_text(encoding="utf-8"))
    if not items:
        return {}
    if isinstance(items[0], str):
        now = utc_now_iso()
        return {post_id: SeenPost(post_id=post_id, seen_at=now) for post_id in items}
    seen_posts = [SeenPost.from_dict(item) for item in items]
    return {item.post_id: item for item in seen_posts}


def save_seen_posts(path: Path, seen_posts: dict[str, SeenPost]) -> None:
    payload = [item.to_dict() for item in sorted(seen_posts.values(), key=lambda item: item.seen_at)]
    path.write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )


def load_opportunities(path: Path) -> list[Opportunity]:
    items = json.loads(path.read_text(encoding="utf-8"))
    return [Opportunity.from_dict(item) for item in items]


def save_opportunities(path: Path, opportunities: list[Opportunity]) -> None:
    payload = [opportunity.to_dict() for opportunity in opportunities]
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def prune_seen_posts(seen_posts: dict[str, SeenPost], retention_days: int) -> dict[str, SeenPost]:
    cutoff = _utc_now() - timedelta(days=retention_days)
    return {
        post_id: item
        for post_id, item in seen_posts.items()
        if _parse_iso_datetime(item.seen_at) >= cutoff
    }


def prune_opportunities(
    opportunities: list[Opportunity],
    retention_days: int,
) -> list[Opportunity]:
    cutoff = _utc_now() - timedelta(days=retention_days)
    return [
        opportunity
        for opportunity in opportunities
        if _parse_iso_datetime(opportunity.detected_at) >= cutoff
    ]


def _parse_iso_datetime(value: str) -> datetime:
    if not value:
        return _utc_now()
    normalized = value.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized).astimezone(timezone.utc)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)
