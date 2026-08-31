from __future__ import annotations

import json
import sqlite3
import uuid
from typing import Any, Optional

from backend.ai.provider import NewsAIProvider, editorial_provider
from backend.ai.schemas import EditorialPipelineResult
from backend.config import AISettings
from backend.sources.base import RawContent, iso
from backend.sources.normalize import clean_text


def _raw_from_row(row: sqlite3.Row) -> RawContent:
    metadata = json.loads(row["metadata_json"] or "{}")
    metadata["source_tier"] = row["tier"]
    fulltext = row["fulltext"] if "fulltext" in row.keys() else ""
    fulltext_status = row["content_fulltext_status"] if "content_fulltext_status" in row.keys() else "RSS_ONLY"
    source_content = fulltext if fulltext_status == "AVAILABLE" and fulltext else row["content"]
    return RawContent(
        source_id=row["source_id"],
        source_name=row["source_name"],
        source_type=row["source_type"],
        external_id=row["external_id"],
        url=row["url"],
        canonical_url=row["canonical_url"],
        title=row["title"],
        content=source_content,
        author=row["author"],
        language=row["language"],
        published_at=row["published_at"],
        discovered_at=row["discovered_at"],
        fetched_at=row["fetched_at"],
        metadata=metadata,
        fulltext=fulltext or None,
        fulltext_status=fulltext_status,
    )


def _story_source_rows(connection: sqlite3.Connection, story_id: str) -> list[sqlite3.Row]:
    return connection.execute(
        """SELECT c.*, s.name AS source_name, s.tier
           FROM contents c
           JOIN story_contents sc ON sc.content_id=c.id
           JOIN sources s ON s.id=c.source_id
           WHERE sc.story_id=?
           ORDER BY sc.is_first_report DESC, COALESCE(c.published_at, c.fetched_at) DESC""",
        (story_id,),
    ).fetchall()


def _provider_status(result: EditorialPipelineResult) -> str:
    statuses = [
        result.fact_pack.provider_status,
        result.researched_facts.provider_status,
        result.angle.provider_status,
        result.outline.provider_status,
        result.draft.provider_status,
    ]
    if all(status == "live" for status in statuses):
        return "live"
    if any(status == "fallback" for status in statuses):
        return "fallback"
    return "heuristic"


def _body_coverage(rows: list[sqlite3.Row]) -> str:
    statuses = [row["content_fulltext_status"] for row in rows]
    if statuses and all(status == "AVAILABLE" for status in statuses):
        return "FULLTEXT"
    if any(status == "AVAILABLE" for status in statuses):
        return "MIXED"
    return "RSS_ONLY"


def _draft_body(result: EditorialPipelineResult) -> str:
    paragraphs = []
    seen = set()
    for paragraph in result.draft.paragraphs:
        text = clean_text(paragraph.text)
        if text and text not in seen:
            paragraphs.append(text)
            seen.add(text)
    return "\n\n".join(paragraphs)


def _ascii_letter_ratio(value: str) -> float:
    letters = [character for character in value if character.isalpha()]
    return sum(character.isascii() for character in letters) / max(1, len(letters))


def _needs_conservative_body(body: str, provider_status: str, coverage: str) -> bool:
    # ponytail: conservative 0.50 ceiling catches source-language heuristic
    # prose; lower thresholds need a labelled multilingual body sample.
    return (
        provider_status != "live"
        and coverage == "FULLTEXT"
        # Heuristic source-language text is emitted at the start of the draft;
        # sampling avoids scanning every long body while preserving the guard.
        and _ascii_letter_ratio(body[:256]) >= 0.50
    )


def _limited_body(story: sqlite3.Row, rows: list[sqlite3.Row], coverage: str) -> str:
    summary = clean_text(story["summary_zh"]) or "当前暂无足够的结构化事实。"
    names = "、".join(dict.fromkeys(row["source_name"] for row in rows))
    if coverage == "FULLTEXT":
        note = "正文由已获取的来源正文提取事实后生成；当前使用本地回退表达，仍需人工编辑审阅。"
    elif coverage == "MIXED":
        note = "部分来源已获取正文，部分来源仍只有 RSS 摘要；以下内容按可用证据整理，未获取部分不视为完整原文。"
    else:
        note = "当前仅获取到 RSS 摘要，尚未取得可用的来源正文；请通过原始链接核对完整报道。"
    return f"{summary}\n\n{note} 来源：{names or '未标明'}。"


def body_for_display(story: Any, rows: list[Any] | None = None) -> str:
    """Return a safe user-facing body without exposing heuristic source prose."""
    body = clean_text(story.get("body_zh", "") if isinstance(story, dict) else story["body_zh"])
    provider_status = story.get("body_provider_status", "") if isinstance(story, dict) else story["body_provider_status"]
    coverage = story.get("body_coverage", "RSS_ONLY") if isinstance(story, dict) else story["body_coverage"]
    # Non-live FULLTEXT bodies are generated from source-language facts by the
    # heuristic path; the conservative summary is safer and avoids rescanning
    # every historical body on each API list request.
    if provider_status != "live" and coverage == "FULLTEXT":
        return _limited_body(story, rows or [], coverage)
    return body


def _persist_story_body(
    connection: sqlite3.Connection,
    story: sqlite3.Row,
    rows: list[sqlite3.Row],
    result: EditorialPipelineResult,
) -> dict[str, Any]:
    provider_status = _provider_status(result)
    coverage = _body_coverage(rows)
    body = _draft_body(result) if provider_status == "live" or coverage == "FULLTEXT" else ""
    if _needs_conservative_body(body, provider_status, coverage):
        body = ""
    if not body:
        body = _limited_body(story, rows, coverage)
    use_generated_heading = provider_status == "live" and clean_text(result.draft.title)
    title = clean_text(result.draft.title) if use_generated_heading else story["title_zh"]
    summary = clean_text(result.draft.dek) if use_generated_heading else story["summary_zh"]
    connection.execute(
        """UPDATE stories SET title_zh=?, summary_zh=?, body_zh=?, body_generated_at=?,
           body_version=?, body_provider_status=?, body_coverage=? WHERE id=?""",
        (
            title or story["title_zh"],
            summary or story["summary_zh"],
            body,
            iso(),
            "story_body.v1",
            provider_status,
            coverage,
            story["id"],
        ),
    )
    return {
        "provider_status": provider_status,
        "coverage": coverage,
        "paragraphs": len(result.draft.paragraphs),
    }


def _editorial_provider(use_ai: bool) -> NewsAIProvider:
    if use_ai:
        return editorial_provider()
    return NewsAIProvider(AISettings(provider="heuristic"))


def refresh_story_body(
    connection: sqlite3.Connection,
    story_id: str,
    use_ai: bool = True,
    supporting_limit: int = 8,
    provider: Optional[NewsAIProvider] = None,
) -> dict[str, Any]:
    story = connection.execute("SELECT * FROM stories WHERE id=?", (story_id,)).fetchone()
    rows = _story_source_rows(connection, story_id)
    if story is None or not rows:
        raise LookupError("story not found or has no source content")
    primary = _raw_from_row(rows[0])
    supporting = [_raw_from_row(row) for row in rows[1:supporting_limit + 1]]
    result = (provider or _editorial_provider(use_ai)).buildEditorialDraft(primary, supporting)
    persisted = _persist_story_body(connection, story, rows, result)
    connection.commit()
    return persisted


def backfill_story_bodies(connection: sqlite3.Connection) -> int:
    rows = connection.execute(
        "SELECT id FROM stories WHERE body_version='story_body.legacy.v0' OR trim(body_zh)=''"
    ).fetchall()
    for row in rows:
        refresh_story_body(connection, row["id"], use_ai=False)
    return len(rows)


def build_story_editorial_draft(
    connection: sqlite3.Connection,
    story_id: str,
    supporting_limit: int = 4,
    provider: Optional[NewsAIProvider] = None,
) -> tuple[str, EditorialPipelineResult]:
    rows = _story_source_rows(connection, story_id)
    if not rows:
        raise LookupError("story not found or has no source content")
    story = connection.execute("SELECT * FROM stories WHERE id=?", (story_id,)).fetchone()
    primary = _raw_from_row(rows[0])
    supporting = [_raw_from_row(row) for row in rows[1:supporting_limit + 1]]
    result = (provider or editorial_provider()).buildEditorialDraft(primary, supporting)
    _persist_story_body(connection, story, rows, result)
    draft_id = "draft_" + uuid.uuid4().hex[:16]
    connection.execute(
        """INSERT INTO editorial_drafts
           (id, story_id, draft_json, audit_json, provider_status, ready_to_publish, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            draft_id,
            story_id,
            result.draft.model_dump_json(),
            result.final_audit.model_dump_json(),
            result.draft.provider_status,
            int(result.final_audit.ready_to_publish),
            iso(),
        ),
    )
    connection.commit()
    return draft_id, result


def latest_editorial_draft(connection: sqlite3.Connection, story_id: str) -> Any:
    row = connection.execute(
        """SELECT d.id, d.story_id, d.draft_json, d.audit_json, d.provider_status,
                  d.ready_to_publish, d.created_at, st.source_count AS story_source_count
           FROM editorial_drafts d
           JOIN stories st ON st.id=d.story_id
           WHERE d.story_id=? ORDER BY d.created_at DESC LIMIT 1""",
        (story_id,),
    ).fetchone()
    if row is None:
        return None
    payload = dict(row)
    payload["draft"] = json.loads(payload.pop("draft_json"))
    payload["audit"] = json.loads(payload.pop("audit_json"))
    story_source_count = int(payload.pop("story_source_count", 0))
    payload["audit"].setdefault("all_ai_stages_live", payload["provider_status"] == "live")
    payload["audit"].setdefault("multi_source_research", story_source_count >= 2)
    payload["ready_to_publish"] = bool(payload["ready_to_publish"])
    return payload
