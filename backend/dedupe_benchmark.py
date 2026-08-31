"""Offline exact-title de-duplication benchmark (ISSUE-009).

Replays the split-group query from ``docs/agent/DEDUP_BENCHMARK.md`` against a
SQLite snapshot and measures how the current conservative exact-title guard and
``classify()`` treat every historically split pair. No network calls, no
fabricated labels: each measured pair is real story-linked Content from the
given database.

Usage::

    python3 -m backend.dedupe_benchmark [--db PATH] [--min-length 24]

The database is opened read-only; migrations are never applied.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Optional
from urllib.parse import quote

from backend.ai.heuristic import enrich, tokenize
from backend.config import db_path
from backend.sources.base import RawContent
from backend.stories.engine import _is_broad_title, _same_specific_title, classify


def normalize_title(title: str) -> str:
    lowered = title.strip().casefold()
    for punctuation in ("'", "\u2019", "\u2018"):
        lowered = lowered.replace(punctuation, "")
    return lowered


def split_groups(connection: sqlite3.Connection, min_length: int = 24) -> list[dict[str, Any]]:
    """Content rows whose normalized title matches across >=2 sources and >=2 stories."""
    rows = connection.execute(
        """WITH norm AS (
               SELECT id, source_id, title,
                      LOWER(REPLACE(REPLACE(REPLACE(title, '''', ''), char(8217), ''), char(8216), '')) AS nt
               FROM contents
           ),
           groups AS (
               SELECT nt, COUNT(DISTINCT norm.id) AS nrows,
                      COUNT(DISTINCT s.id) AS nsources,
                      COUNT(DISTINCT sc.story_id) AS nstories
               FROM norm
               JOIN story_contents sc ON sc.content_id = norm.id
               JOIN sources s ON s.id = norm.source_id
               WHERE LENGTH(nt) >= ?
               GROUP BY nt
               HAVING nsources >= 2 AND nstories >= 2
           )
           SELECT norm.id AS content_id, norm.source_id, sc.story_id, norm.title, groups.nt
           FROM norm
           JOIN story_contents sc ON sc.content_id = norm.id
           JOIN groups ON groups.nt = norm.nt
           ORDER BY groups.nt, norm.id""",
        (min_length,),
    ).fetchall()
    members: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        members.setdefault(row["nt"], []).append(
            {
                "content_id": row["content_id"],
                "source_id": row["source_id"],
                "story_id": row["story_id"],
                "title": row["title"],
            }
        )
    result = []
    for nt, group in members.items():
        result.append(
            {
                "normalized_title": nt,
                "rows": len(group),
                "sources": len({member["source_id"] for member in group}),
                "stories": len({member["story_id"] for member in group}),
                "members": group,
            }
        )
    return result


def _pair_for(group: dict[str, Any]) -> Optional[tuple[dict[str, Any], dict[str, Any]]]:
    """First pair of rows in the group that were historically split across stories."""
    for index, left in enumerate(group["members"]):
        for right in group["members"][index + 1:]:
            if left["story_id"] != right["story_id"]:
                return left, right
    return None


def guard_eligibility(
    left_title: str,
    right_title: str,
    left_entities: set[str],
    right_entities: set[str],
) -> tuple[bool, Optional[str]]:
    """The conservative exact-title guard: identical title, >=5 tokens, no broad
    marker, at least one shared non-FIA entity (as documented in DEDUP_BENCHMARK.md)."""
    if not _same_specific_title(left_title, right_title):
        if _is_broad_title(left_title) or _is_broad_title(right_title):
            return False, "broad_marker"
        if len(tokenize(left_title)) < 5 or len(tokenize(right_title)) < 5:
            return False, "short_title"
        return False, "title_mismatch"
    if not (left_entities & right_entities) - {"fia"}:
        return False, "no_shared_entity"
    return True, None


def replay_pair(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Classify the historically split pair as the pipeline would see it now."""
    left_raw = RawContent(
        left["content_id"], "benchmark", "rss", left["content_id"],
        f"https://fixture.invalid/{left['content_id']}", f"https://fixture.invalid/{left['content_id']}",
        left["title"], left["title"], None, "en", None, "now", "now", "now",
    )
    right_raw = RawContent(
        right["content_id"], "benchmark", "rss", right["content_id"],
        f"https://fixture.invalid/{right['content_id']}", f"https://fixture.invalid/{right['content_id']}",
        right["title"], right["title"], None, "en", None, "now", "now", "now",
    )
    left_enrich = enrich(left_raw, "SPECIALIST_MEDIA")
    right_enrich = enrich(right_raw, "SPECIALIST_MEDIA")
    story = {
        "title_en": left_raw.title,
        "entities_json": json.dumps([entity.normalized_name for entity in left_enrich.entities]),
        "keywords_json": json.dumps(left_enrich.keywords),
    }
    eligible, reason = guard_eligibility(
        left_raw.title,
        right_raw.title,
        {entity.normalized_name for entity in left_enrich.entities},
        {entity.normalized_name for entity in right_enrich.entities},
    )
    relationship, confidence = classify(right_enrich, story)
    return {
        "eligible": eligible,
        "reason": reason,
        "relationship": relationship,
        "confidence": round(confidence, 3),
    }


def run_replay(connection: sqlite3.Connection, min_length: int = 24) -> dict[str, Any]:
    groups = split_groups(connection, min_length)
    ineligible_reasons: Counter[str] = Counter()
    relationships: Counter[str] = Counter()
    pairs: list[dict[str, Any]] = []
    for group in groups:
        pair = _pair_for(group)
        if pair is None:
            continue
        left, right = pair
        outcome = replay_pair(left, right)
        if not outcome["eligible"]:
            ineligible_reasons[outcome["reason"] or "unknown"] += 1
        relationships[outcome["relationship"]] += 1
        pairs.append(
            {
                "normalized_title": group["normalized_title"][:80],
                "sources": group["sources"],
                "stories": group["stories"],
                "guard_eligible": outcome["eligible"],
                "guard_reason": outcome["reason"],
                "relationship": outcome["relationship"],
                "confidence": outcome["confidence"],
            }
        )
    return {
        "groups": len(groups),
        "rows": sum(group["rows"] for group in groups),
        "replayed_pairs": len(pairs),
        "guard": {
            "eligible": len(pairs) - sum(ineligible_reasons.values()),
            "ineligible_reasons": dict(ineligible_reasons),
        },
        "classify": dict(relationships),
        "pairs": pairs,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=None, help="SQLite snapshot path (default: F1_DB_PATH)")
    parser.add_argument("--min-length", type=int, default=24, help="minimum normalized title length (default: 24)")
    args = parser.parse_args(argv)

    path = args.db or str(db_path())
    try:
        resolved = Path(path).expanduser().resolve()
        connection = sqlite3.connect(
            f"file:{quote(str(resolved))}?mode=ro", uri=True, timeout=5
        )
        connection.row_factory = sqlite3.Row
    except sqlite3.Error as exc:
        print(json.dumps({"error": f"cannot open {path}: {exc}"}, ensure_ascii=False), file=sys.stderr)
        return 2
    try:
        result = run_replay(connection, args.min_length)
    except sqlite3.Error as exc:
        print(json.dumps({"error": f"query failed on {path}: {exc}"}, ensure_ascii=False), file=sys.stderr)
        return 2
    finally:
        connection.close()
    result["db"] = path
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
