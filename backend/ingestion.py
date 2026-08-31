from __future__ import annotations

import json
import logging
import os
import sqlite3
import time
import urllib.error
import uuid
from dataclasses import replace
from datetime import datetime, timezone
from threading import Lock
from typing import Optional

from backend.ai.heuristic import enrich as heuristic_enrich
from backend.ai.provider import enrich
from backend.db.core import init_db
from backend.editorial import refresh_story_body
from backend.sources.base import RawContent, SourceConfig, iso
from backend.sources.article import FullTextResult, fetch_fulltext
from backend.sources.normalize import content_hash
from backend.sources.registry import SOURCES
from backend.sources.rss import fetch
from backend.stories.engine import attach_content
from backend.sources.x_reader import fetch as fetch_x, fetch_many as fetch_x_many, record_ingest


logger = logging.getLogger(__name__)
_INGEST_LOCK = Lock()
_RECOVERY_ATTEMPTED: set[str] = set()
_RECOVERY_LIMIT = 20


def seed_sources(connection: sqlite3.Connection) -> None:
    for source in SOURCES:
        connection.execute(
            """INSERT INTO sources
            (id, name, type, homepage, feed_url, language, country, tier,
             enabled, fetch_interval_seconds, requires_auth, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET name=excluded.name, feed_url=excluded.feed_url,
              tier=excluded.tier, enabled=excluded.enabled,
              fetch_interval_seconds=excluded.fetch_interval_seconds,
              requires_auth=excluded.requires_auth,
              metadata_json=CASE WHEN excluded.metadata_json <> '{}' THEN excluded.metadata_json ELSE sources.metadata_json END""",
            (
                source.id, source.name, source.type, source.homepage, source.feed_url,
                source.language, source.country, source.tier,
                source.fetch_interval_seconds, int(source.requires_auth),
                json.dumps(source.metadata, ensure_ascii=False),
            ),
            )
    configured_x_ids = tuple(
        source.id for source in SOURCES if source.type in {"twitter", "social", "x"}
    )
    if configured_x_ids:
        placeholders = ",".join("?" for _ in configured_x_ids)
        connection.execute(
            f"""UPDATE sources SET enabled=0, health='disabled', last_failure_at=NULL
                WHERE type IN ('twitter', 'social', 'x') AND id NOT IN ({placeholders})""",
            configured_x_ids,
        )
    else:
        connection.execute(
            """UPDATE sources SET enabled=0, health='disabled', last_failure_at=NULL
               WHERE type IN ('twitter', 'social', 'x')"""
        )
    connection.commit()


def _source_config(row: sqlite3.Row) -> SourceConfig:
    try:
        metadata = json.loads(row["metadata_json"] or "{}")
    except (TypeError, json.JSONDecodeError):
        metadata = {}
    if not isinstance(metadata, dict):
        metadata = {}
    return SourceConfig(
        id=row["id"], name=row["name"], type=row["type"], homepage=row["homepage"],
        feed_url=row["feed_url"], language=row["language"], country=row["country"],
        tier=row["tier"], fetch_interval_seconds=row["fetch_interval_seconds"],
        requires_auth=bool(row["requires_auth"]),
        metadata=metadata,
    )


def _content_id(raw: RawContent) -> str:
    return "content_" + uuid.uuid5(uuid.NAMESPACE_URL, f"{raw.source_id}:{raw.canonical_url}").hex[:16]


def _fetch_with_retry(source: SourceConfig) -> list[RawContent]:
    if source.type in {"twitter", "social", "x"}:
        return fetch_x(source)
    fetcher = fetch
    last_error = None
    for attempt in range(2):
        try:
            return fetcher(source)
        except (OSError, urllib.error.URLError, TimeoutError, ValueError) as exc:
            last_error = exc
            if attempt == 0:
                time.sleep(0.2)
                continue
            raise
    raise last_error or RuntimeError("source fetch failed")


def _insert_content(connection: sqlite3.Connection, raw: RawContent) -> Optional[sqlite3.Row]:
    if raw.source_type in {"twitter", "social", "x"} and raw.external_id:
        existing = connection.execute(
            """SELECT * FROM contents
               WHERE source_type IN ('twitter', 'social', 'x') AND external_id=?
               ORDER BY fetched_at LIMIT 1""",
            (raw.external_id,),
        ).fetchone()
        if existing is not None:
            return None
    content_id = _content_id(raw)
    digest = content_hash(raw.title, raw.content)
    cursor = connection.execute(
        """INSERT OR IGNORE INTO contents
        (id, source_id, source_type, external_id, url, canonical_url, title, content,
         author, language, published_at, discovered_at, fetched_at, content_hash,
         metadata_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            content_id, raw.source_id, raw.source_type, raw.external_id, raw.url,
            raw.canonical_url, raw.title, raw.content, raw.author, raw.language,
            raw.published_at, raw.discovered_at, raw.fetched_at, digest,
            json.dumps(raw.metadata, ensure_ascii=False),
        ),
    )
    if cursor.rowcount == 0:
        return None
    return connection.execute("SELECT * FROM contents WHERE id=?", (content_id,)).fetchone()


def _store_fulltext(connection: sqlite3.Connection, content_id: str, result: FullTextResult) -> None:
    connection.execute(
        """UPDATE contents SET fulltext=?, content_fulltext_status=?,
           fulltext_fetched_at=?, fulltext_error=? WHERE id=?""",
        (result.text, result.status, result.fetched_at, result.error, content_id),
    )


def _source_due(row: sqlite3.Row, now: datetime) -> bool:
    timestamps = []
    for value in (row["last_success_at"], row["last_failure_at"]):
        if not value:
            continue
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            continue
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        timestamps.append(parsed.astimezone(timezone.utc))
    if not timestamps:
        return True
    interval = max(30, int(row["fetch_interval_seconds"] or 900))
    return (now.astimezone(timezone.utc) - max(timestamps)).total_seconds() >= interval


def _x_batch_limit() -> int:
    try:
        return max(1, min(int(os.environ.get("X_MAX_SOURCES_PER_BATCH", "2")), 10))
    except ValueError:
        return 2


def _ingest_source(
    connection: sqlite3.Connection,
    row: sqlite3.Row,
    use_ai: bool,
    result: dict,
    story_ids: set[str],
    fetched_items: list[RawContent] | Exception | None = None,
) -> None:
    result["sources"] += 1
    source = _source_config(row)
    try:
        if isinstance(fetched_items, Exception):
            raise fetched_items
        items = _fetch_with_retry(source) if fetched_items is None else fetched_items
        result["fetched"] += len(items)
        for raw in items:
            content = _insert_content(connection, raw)
            if content is None:
                if raw.source_type in {"twitter", "social", "x"}:
                    result["duplicate_tweets"] += 1
                    record_ingest(duplicate_tweets=1)
                continue
            result["new_content"] += 1
            if raw.source_type in {"twitter", "social", "x"}:
                result["new_tweets"] += 1
                record_ingest(new_tweets=1)
            # Keep the write transaction out of full-text and AI network calls.
            connection.commit()
            fulltext = (
                FullTextResult(raw.content, "AVAILABLE", raw.fetched_at)
                if raw.source_type in {"twitter", "social", "x"}
                else fetch_fulltext(raw.url)
            )
            result["fulltext"][fulltext.status] = result["fulltext"].get(fulltext.status, 0) + 1
            _store_fulltext(connection, content["id"], fulltext)
            connection.commit()
            processing_raw = replace(
                raw,
                content=fulltext.text if fulltext.status == "AVAILABLE" else raw.content,
                fulltext=fulltext.text or None,
                fulltext_status=fulltext.status,
            )
            enrichment = enrich(processing_raw, row["tier"]) if use_ai else heuristic_enrich(processing_raw, row["tier"])
            connection.execute(
                "UPDATE contents SET relevant=?, enrichment_json=? WHERE id=?",
                (int(enrichment.is_f1_relevant), enrichment.model_dump_json(), content["id"]),
            )
            if not enrichment.is_f1_relevant:
                continue
            relation = attach_content(connection, content, enrichment, row["tier"])
            story_ids.add(relation["story_id"])
            result["relationships"][relation["relationship"]] = result["relationships"].get(relation["relationship"], 0) + 1
            if relation["relationship"] == "FIRST_REPORT":
                result["new_stories"] += 1
            connection.commit()
        connection.execute(
            "UPDATE sources SET health='healthy', last_success_at=?, last_failure_at=NULL WHERE id=?",
            (iso(), source.id),
        )
    except Exception as exc:
        logger.warning("source fetch failed source=%s error=%s", source.id, type(exc).__name__)
        result["errors"].append({"source_id": source.id, "error": type(exc).__name__})
        connection.execute(
            "UPDATE sources SET health=?, last_failure_at=? WHERE id=?",
            (f"error: {type(exc).__name__}: {str(exc)[:180]}", iso(), source.id),
        )


def _recover_unenriched_content(
    connection: sqlite3.Connection,
    result: dict,
    story_ids: set[str],
) -> None:
    """Retry bounded rows left between content insert and enrichment.

    Recovery is deterministic so a scheduler pass never creates an unexpected
    live-model call for content that was already fetched.
    """
    rows = connection.execute(
        """SELECT c.*, s.name AS source_name, s.tier AS source_tier
           FROM contents c JOIN sources s ON s.id=c.source_id
           WHERE c.relevant IS NULL AND c.enrichment_json='{}'
           ORDER BY c.discovered_at LIMIT ?""",
        (_RECOVERY_LIMIT,),
    ).fetchall()
    for row in rows:
        content_id = row["id"]
        if content_id in _RECOVERY_ATTEMPTED:
            continue
        _RECOVERY_ATTEMPTED.add(content_id)
        try:
            try:
                metadata = json.loads(row["metadata_json"] or "{}")
            except (TypeError, json.JSONDecodeError):
                metadata = {}
            if not isinstance(metadata, dict):
                metadata = {}
            fulltext_status = row["content_fulltext_status"] or "RSS_ONLY"
            fulltext = row["fulltext"] if fulltext_status == "AVAILABLE" else None
            raw = RawContent(
                source_id=row["source_id"], source_name=row["source_name"],
                source_type=row["source_type"], external_id=row["external_id"],
                url=row["url"], canonical_url=row["canonical_url"],
                title=row["title"], content=fulltext or row["content"],
                author=row["author"], language=row["language"],
                published_at=row["published_at"], discovered_at=row["discovered_at"],
                fetched_at=row["fetched_at"], metadata=metadata,
                fulltext=fulltext, fulltext_status=fulltext_status,
            )
            enrichment = heuristic_enrich(raw, row["source_tier"])
            connection.execute(
                "UPDATE contents SET relevant=?, enrichment_json=? WHERE id=?",
                (int(enrichment.is_f1_relevant), enrichment.model_dump_json(), content_id),
            )
            result["recovered_content"] += 1
            if enrichment.is_f1_relevant:
                relation = attach_content(connection, row, enrichment, row["source_tier"])
                story_ids.add(relation["story_id"])
                result["relationships"][relation["relationship"]] = result["relationships"].get(relation["relationship"], 0) + 1
                if relation["relationship"] == "FIRST_REPORT":
                    result["new_stories"] += 1
            connection.commit()
        except Exception as exc:
            connection.rollback()
            logger.warning("unenriched content recovery failed content=%s error=%s", content_id, type(exc).__name__)
            result["errors"].append({"content_id": content_id, "error": f"recovery:{type(exc).__name__}"})


def _refresh_story_bodies(
    connection: sqlite3.Connection,
    story_ids: set[str],
    use_ai: bool,
    result: dict,
) -> None:
    for story_id in sorted(story_ids):
        try:
            refresh_story_body(connection, story_id, use_ai=use_ai)
            result["body_refreshes"] += 1
        except Exception as exc:
            logger.warning("story body refresh failed story=%s error=%s", story_id, type(exc).__name__)
            result["errors"].append({"story_id": story_id, "error": f"body:{type(exc).__name__}"})
            connection.execute(
                """UPDATE stories SET body_zh=summary_zh, body_generated_at=?,
                   body_version='story_body.fallback.v1', body_provider_status='fallback'
                   WHERE id=? AND trim(body_zh)=''""",
                (iso(), story_id),
            )


def _run_ingest(use_ai: bool, due_only: bool) -> dict:
    connection = init_db()
    result = {
        "sources": 0,
        "fetched": 0,
        "new_content": 0,
        "new_tweets": 0,
        "duplicate_tweets": 0,
        "new_stories": 0,
        "relationships": {},
        "fulltext": {},
        "body_refreshes": 0,
        "recovered_content": 0,
        "errors": [],
        "deferred_sources": [],
    }
    try:
        seed_sources(connection)
        story_ids: set[str] = set()
        _recover_unenriched_content(connection, result, story_ids)
        now = datetime.now(timezone.utc)
        source_rows = connection.execute("SELECT * FROM sources WHERE enabled=1 ORDER BY name").fetchall()
        due_rows = [
            row for row in source_rows
            if not due_only or _source_due(row, now)
        ]
        x_rows = [row for row in due_rows if row["type"] in {"twitter", "social", "x"}]
        # ponytail: bounded X batch protects one session; use an official API/List for higher coverage.
        x_rows = sorted(
            x_rows,
            key=lambda row: (
                max(row["last_success_at"] or "", row["last_failure_at"] or ""),
                row["name"],
            ),
        )
        batch_limit = _x_batch_limit()
        selected_x_rows = x_rows[:batch_limit]
        selected_x_ids = {row["id"] for row in selected_x_rows}
        result["deferred_sources"] = [row["id"] for row in x_rows[batch_limit:]]
        x_results = fetch_x_many([_source_config(row) for row in selected_x_rows]) if selected_x_rows else {}
        for row in due_rows:
            if row["type"] in {"twitter", "social", "x"} and row["id"] not in selected_x_ids:
                continue
            fetched_items = x_results.get(row["id"]) if row["id"] in selected_x_ids else None
            _ingest_source(connection, row, use_ai, result, story_ids, fetched_items)
            connection.commit()
        _refresh_story_bodies(connection, story_ids, use_ai, result)
        connection.commit()
        return result
    finally:
        connection.close()


def ingest_all(use_ai: bool = True) -> dict:
    with _INGEST_LOCK:
        return _run_ingest(use_ai=use_ai, due_only=False)


def ingest_due_sources(use_ai: bool = False) -> dict:
    with _INGEST_LOCK:
        return _run_ingest(use_ai=use_ai, due_only=True)
