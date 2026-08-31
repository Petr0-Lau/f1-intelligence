from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: Optional[datetime] = None) -> str:
    return (value or utc_now()).astimezone(timezone.utc).isoformat()


@dataclass(frozen=True)
class SourceConfig:
    id: str
    name: str
    type: str
    homepage: str
    feed_url: str
    language: str
    country: str
    tier: str
    fetch_interval_seconds: int = 900
    requires_auth: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RawContent:
    source_id: str
    source_name: str
    source_type: str
    external_id: Optional[str]
    url: str
    canonical_url: str
    title: str
    content: str
    author: Optional[str]
    language: str
    published_at: Optional[str]
    discovered_at: str
    fetched_at: str
    metadata: dict[str, Any] = field(default_factory=dict)
    fulltext: Optional[str] = None
    fulltext_status: str = "RSS_ONLY"
