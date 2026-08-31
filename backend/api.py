from __future__ import annotations

import json
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.config import ai_settings
from backend.db.core import init_db
from backend.ai.heuristic import is_explicit_non_f1_only, title_for_display
from backend.editorial import body_for_display, build_story_editorial_draft, latest_editorial_draft
from backend.ingestion import ingest_all, seed_sources
from backend.model_test import (
    DEFAULT_ANALYSIS_INSTRUCTION,
    ModelTestRunResult,
    public_profiles,
    run_model_test,
)
from backend.ranking import story_score
from backend.sources.normalize import clean_text
from backend.sources.x_reader import status as x_reader_status


router = APIRouter(prefix="/api")


class ModelTestRequest(BaseModel):
    rss_url: str = Field(min_length=1, max_length=2048)
    instruction: str = Field(default=DEFAULT_ANALYSIS_INSTRUCTION, max_length=4000)
    article_index: int = Field(default=0, ge=0, le=9)
    provider_ids: list[str] = Field(default_factory=list, max_length=6)


def _row_dict(row):
    return dict(row) if row else None


def _story_payload(connection, row):
    payload = dict(row)
    stored_title = payload.get("title_zh") or ""
    display_title = title_for_display(payload)
    if display_title != stored_title:
        summary = payload.get("summary_zh") or ""
        if summary.startswith(stored_title):
            payload["summary_zh"] = display_title + summary[len(stored_title):]
    payload["title_zh"] = display_title
    payload["body_zh"] = body_for_display(payload)
    payload["score"] = story_score(payload)
    payload["keywords"] = json.loads(payload.pop("keywords_json") or "[]")
    payload["entities"] = json.loads(payload.pop("entities_json") or "[]")
    if "timeline_enabled" in payload:
        payload["timeline_enabled"] = bool(payload["timeline_enabled"])
    payload.pop("claims_json", None)
    payload.pop("created_at", None)
    payload.pop("updated_at", None)
    return payload


def _hidden_non_f1_story_ids(connection) -> set[str]:
    """Hide historic rows that the current intake boundary would reject."""
    rows = connection.execute(
        """SELECT sc.story_id, c.title, c.enrichment_json
           FROM story_contents sc JOIN contents c ON c.id=sc.content_id"""
    ).fetchall()
    decisions: dict[str, list[bool]] = {}
    for row in rows:
        try:
            enrichment = json.loads(row["enrichment_json"] or "{}")
        except json.JSONDecodeError:
            enrichment = {}
        entity_names = {
            entity.get("normalized_name")
            for entity in enrichment.get("entities", [])
            if isinstance(entity, dict) and entity.get("normalized_name")
        }
        decisions.setdefault(row["story_id"], []).append(
            is_explicit_non_f1_only(row["title"], entity_names)
        )
    return {story_id for story_id, flags in decisions.items() if flags and all(flags)}


@router.get("/health")
def health():
    connection = init_db()
    version = connection.execute("SELECT MAX(version) AS version FROM schema_migrations").fetchone()["version"]
    sources = connection.execute("SELECT COUNT(*) AS count FROM sources WHERE enabled=1").fetchone()["count"]
    stories = connection.execute("SELECT COUNT(*) AS count FROM stories").fetchone()["count"]
    connection.close()
    settings = ai_settings()
    return {
        "status": "ok",
        "migration": version,
        "enabled_sources": sources,
        "stories": stories,
        "ai_provider": settings.provider,
        "ai_enabled": settings.enabled,
        "ai_model": settings.model,
        "x_reader": x_reader_status(),
    }


@router.get("/stories")
def stories(section: str = Query("today", pattern="^(today|latest|developing)$"), limit: int = Query(30, ge=1, le=100)):
    connection = init_db()
    rows = connection.execute("SELECT * FROM stories").fetchall()
    hidden_story_ids = _hidden_non_f1_story_ids(connection)
    connection.close()
    payload = [_story_payload(None, row) for row in rows if row["id"] not in hidden_story_ids]
    if section == "latest":
        payload.sort(key=lambda story: story["last_updated_at"], reverse=True)
    elif section == "developing":
        payload = [
            story for story in payload
            if story.get("story_type") == "DEVELOPING" and story.get("timeline_enabled") and story["velocity"] > 0
        ]
        payload.sort(key=lambda story: (story["velocity"], story["last_updated_at"]), reverse=True)
    else:
        payload.sort(key=lambda story: story["score"], reverse=True)
    return {"section": section, "items": payload[:limit]}


@router.get("/stories/{story_id}")
def story_detail(story_id: str):
    connection = init_db()
    row = connection.execute("SELECT * FROM stories WHERE id=?", (story_id,)).fetchone()
    if row is None:
        connection.close()
        raise HTTPException(status_code=404, detail="story not found")
    payload = _story_payload(connection, row)
    payload["timeline"] = []
    if payload.get("timeline_enabled"):
        for event in connection.execute(
            """SELECT event_type, significance, title_zh, description_zh,
                      supporting_content_ids_json, body_en, body_zh, occurred_at, created_at
               FROM story_events WHERE story_id=? ORDER BY COALESCE(occurred_at, created_at)""",
            (story_id,),
        ).fetchall():
            event_payload = dict(event)
            event_payload["title_zh"] = event_payload["title_zh"] or event_payload["body_zh"]
            event_payload["description_zh"] = event_payload["description_zh"] or event_payload["body_zh"]
            event_payload["event_time"] = event_payload["occurred_at"]
            try:
                event_payload["supporting_content_ids"] = json.loads(event_payload.pop("supporting_content_ids_json") or "[]")
            except json.JSONDecodeError:
                event_payload["supporting_content_ids"] = []
            payload["timeline"].append(event_payload)
    payload["sources"] = []
    for source in connection.execute(
        """SELECT c.id, c.title, c.url, c.canonical_url, c.author, c.published_at,
                  c.content, c.content_fulltext_status, c.fulltext_fetched_at,
                  s.name AS source_name, s.tier, sc.relationship, sc.is_first_report
           FROM contents c JOIN story_contents sc ON sc.content_id=c.id
           JOIN sources s ON s.id=c.source_id WHERE sc.story_id=?
           ORDER BY COALESCE(c.published_at, c.fetched_at)""",
        (story_id,),
    ).fetchall():
        source_payload = dict(source)
        content = clean_text(source_payload.pop("content", ""))
        source_payload["excerpt"] = content[:360] + ("…" if len(content) > 360 else "")
        payload["sources"].append(source_payload)
    connection.close()
    return payload


@router.post("/stories/{story_id}/editorial-draft")
def create_editorial_draft(story_id: str, supporting_limit: int = Query(4, ge=0, le=8)):
    connection = init_db()
    try:
        draft_id, result = build_story_editorial_draft(connection, story_id, supporting_limit)
    except LookupError as exc:
        connection.close()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception:
        connection.close()
        raise
    connection.close()
    return {
        "id": draft_id,
        "story_id": story_id,
        "draft": result.draft.model_dump(mode="json"),
        "audit": result.final_audit.model_dump(mode="json"),
        "pipeline": {
            "fact_pack": result.fact_pack.model_dump(mode="json"),
            "researched_facts": result.researched_facts.model_dump(mode="json"),
            "angle": result.angle.model_dump(mode="json"),
            "outline": result.outline.model_dump(mode="json"),
            "attribution": result.attribution.model_dump(mode="json"),
            "certainty": result.certainty.model_dump(mode="json"),
            "similarity": result.similarity.model_dump(mode="json"),
        },
    }


@router.get("/stories/{story_id}/editorial-draft")
def get_editorial_draft(story_id: str):
    connection = init_db()
    payload = latest_editorial_draft(connection, story_id)
    connection.close()
    if payload is None:
        raise HTTPException(status_code=404, detail="editorial draft not found")
    return payload


@router.get("/search")
def search(q: str = Query(..., min_length=2, max_length=100), limit: int = Query(30, ge=1, le=100)):
    connection = init_db()
    like = f"%{q.strip()}%"
    rows = connection.execute(
        """SELECT DISTINCT st.* FROM stories st
           LEFT JOIN story_entities se ON se.story_id=st.id
           LEFT JOIN entities e ON e.id=se.entity_id
           WHERE st.title_en LIKE ? OR st.title_zh LIKE ? OR st.summary_en LIKE ?
              OR st.summary_zh LIKE ? OR e.name LIKE ? OR e.normalized_name LIKE ?
           ORDER BY st.last_updated_at DESC LIMIT ?""",
        (like, like, like, like, like, like, limit),
    ).fetchall()
    hidden_story_ids = _hidden_non_f1_story_ids(connection)
    connection.close()
    return {
        "query": q,
        "items": [_story_payload(None, row) for row in rows if row["id"] not in hidden_story_ids],
    }


@router.get("/sources")
def sources():
    connection = init_db()
    rows = [dict(row) for row in connection.execute("SELECT * FROM sources ORDER BY name").fetchall()]
    connection.close()
    return {"items": rows}


@router.get("/model-test/config")
def model_test_config():
    try:
        return {"items": public_profiles()}
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/model-test/run")
def model_test_run(request: ModelTestRequest) -> dict:
    try:
        result: ModelTestRunResult = run_model_test(
            rss_url=request.rss_url,
            instruction=request.instruction,
            article_index=request.article_index,
            provider_ids=request.provider_ids,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result.model_dump(mode="json")


@router.post("/ingest")
def ingest(use_ai: bool = Query(True)):
    return ingest_all(use_ai=use_ai)
