from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime


@dataclass(slots=True)
class RedditPost:
    id: str
    subreddit: str
    title: str
    body: str
    url: str
    permalink: str
    author: str | None
    created_utc: float


@dataclass(slots=True)
class Opportunity:
    post_id: str
    subreddit: str
    title: str
    body: str
    reason: str
    suggested_angle: str
    url: str
    permalink: str
    author: str | None
    created_utc: float
    detected_at: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Opportunity":
        return cls(**data)


@dataclass(slots=True)
class ClassificationResult:
    is_opportunity: bool
    reason: str
    suggested_angle: str


def utc_now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
