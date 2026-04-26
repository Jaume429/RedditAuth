from __future__ import annotations

import json
from pathlib import Path

from app.models import Opportunity


def ensure_data_files(seen_path: Path, opportunities_path: Path) -> None:
    seen_path.parent.mkdir(parents=True, exist_ok=True)
    if not seen_path.exists():
        seen_path.write_text("[]", encoding="utf-8")
    if not opportunities_path.exists():
        opportunities_path.write_text("[]", encoding="utf-8")


def load_seen_posts(path: Path) -> set[str]:
    return set(json.loads(path.read_text(encoding="utf-8")))


def save_seen_posts(path: Path, post_ids: set[str]) -> None:
    path.write_text(
        json.dumps(sorted(post_ids), indent=2),
        encoding="utf-8",
    )


def load_opportunities(path: Path) -> list[Opportunity]:
    items = json.loads(path.read_text(encoding="utf-8"))
    return [Opportunity.from_dict(item) for item in items]


def save_opportunities(path: Path, opportunities: list[Opportunity]) -> None:
    payload = [opportunity.to_dict() for opportunity in opportunities]
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
