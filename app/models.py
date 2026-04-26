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
    reason: str
    suggested_angle: str
    permalink: str
    created_utc: float
    detected_at: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Opportunity":
        return cls(
            post_id=str(data["post_id"]),
            subreddit=str(data["subreddit"]),
            title=str(data["title"]),
            reason=str(data.get("reason", "")).strip(),
            suggested_angle=str(data.get("suggested_angle", "")).strip(),
            permalink=str(data.get("permalink") or data.get("url", "")).strip(),
            created_utc=float(data.get("created_utc", 0.0)),
            detected_at=str(data.get("detected_at", "")).strip(),
        )


@dataclass(slots=True)
class SeenPost:
    post_id: str
    seen_at: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "SeenPost":
        return cls(
            post_id=str(data["post_id"]),
            seen_at=str(data.get("seen_at", "")).strip(),
        )


@dataclass(slots=True)
class ClassificationResult:
    is_opportunity: bool
    reason: str
    suggested_angle: str


def utc_now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
