from __future__ import annotations

from datetime import datetime, timezone
from math import exp
from typing import Optional


_CATEGORY_IMPORTANCE = {
    "FIA": 0.84,
    "TECHNICAL": 0.72,
    "DRIVER": 0.66,
    "TEAM": 0.63,
    "RACE_WEEKEND": 0.58,
    "BREAKING": 0.45,
}
_STATUS_BONUS = {"CONFIRMED": 0.10, "OFFICIAL": 0.07, "MULTI_SOURCE": 0.04}
_PROMOTIONAL_SOCIAL_MARKERS = (
    ": rt ",
    " rt @",
    "collection",
    "womenswear",
    "carfest",
    "things we love to see",
    "getting stuck in",
    "best. day. ever",
    "american drop",
    "not your average washing line",
    "tune in live",
    "join us live",
    "watch all the action",
    "latest episode of beyond the grid",
)


def _importance_component(story: dict) -> float:
    stored = float(story.get("importance_score", 0.5))
    if stored != 0.5:
        return stored
    # Existing rows use the schema default. Derive a bounded value at read time
    # until a labelled backfill can justify rewriting historical importance.
    base = _CATEGORY_IMPORTANCE.get(story.get("category"), 0.45)
    return min(1.0, round(base + _STATUS_BONUS.get(story.get("status"), 0.0), 3))


def _is_obvious_social_promotion(story: dict) -> bool:
    # ponytail: narrow observed phrase list; expand only with a labelled sample.
    title = str(story.get("title_en", "")).casefold()
    return title.lstrip().startswith("@") and any(
        marker in title for marker in _PROMOTIONAL_SOCIAL_MARKERS
    )


def story_score(story: dict, now: Optional[datetime] = None) -> float:
    now = now or datetime.now(timezone.utc)
    updated = datetime.fromisoformat(story["last_updated_at"].replace("Z", "+00:00"))
    age_hours = max(0.0, (now - updated).total_seconds() / 3600)
    freshness = max(0.1, exp(-age_hours / 48))
    diversity = min(1.5, 1 + int(story["source_count"]) * 0.1)
    velocity = min(1.5, 1 + int(story["velocity"]) * 0.1)
    score = _importance_component(story) * freshness * diversity * velocity
    if _is_obvious_social_promotion(story):
        score *= 0.75
    return round(score, 6)
