from __future__ import annotations

import json
import re
import uuid
from typing import Any, Optional

from backend.ai.heuristic import _find_entities, match_topics, tokenize
from backend.ai.schemas import Enrichment
from backend.sources.base import iso


EVENT_ENTITY_NAMES = {
    "dutch grand prix", "zandvoort", "monaco", "italian grand prix", "monza",
    "silverstone", "spa-francorchamps",
}

TIMELINE_RELATIONSHIPS = {
    "FIRST_REPORT", "UPDATE", "CONFIRMATION", "DENIAL", "CONTRADICTION", "OFFICIAL_CONFIRMATION",
}
EVENT_SIGNIFICANCE = {
    "FIRST_REPORT": "NORMAL",
    "UPDATE": "NORMAL",
    "CONFIRMATION": "MAJOR",
    "DENIAL": "MAJOR",
    "CONTRADICTION": "MAJOR",
    "OFFICIAL_CONFIRMATION": "DECISIVE",
}

# Only promote a measured, distinctive phrase when at least two concrete
# entities agree. A broader fuzzy-title merge needs a labelled benchmark.
OBSERVED_SHARED_PHRASES = ("power and influence", "most challenging")


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _load(value: str) -> list[str]:
    try:
        decoded = json.loads(value or "[]")
        return decoded if isinstance(decoded, list) else []
    except json.JSONDecodeError:
        return []


def _overlap(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def _polarity(text: str) -> Optional[bool]:
    lowered = f" {text.casefold().replace('’', chr(39)).replace('‘', chr(39))} "
    # `didn't understand` is a viewpoint, not the negation of a race claim.
    # Keep only explicit claim-level negative markers until a claim parser exists.
    if any(marker in lowered for marker in (" not ", " no ", " never ", " denies ", " denied ", " ruled out ", " without ")):
        return False
    if any(marker in lowered for marker in (" confirmed ", " confirms ", " announced ", " approved ", " accepted ", " will ", " set to ")):
        return True
    return None


def _is_broad_title(text: str) -> bool:
    lowered = text.casefold()
    return any(marker in lowered for marker in ("roundup", "round-up", "q&a", "q and a", "live blog"))


def _same_specific_title(left: str, right: str) -> bool:
    return (
        left.strip().casefold() == right.strip().casefold()
        and len(tokenize(left)) >= 5
        and not _is_broad_title(left)
    )


def classify(enrichment: Enrichment, story: Any) -> tuple[str, float]:
    story_entities = set(_load(story["entities_json"]))
    story_keywords = set(_load(story["keywords_json"]))
    entities = {entity.normalized_name for entity in enrichment.entities}
    entity_overlap = _overlap(entities, story_entities)
    subject_overlap = _overlap(entities - EVENT_ENTITY_NAMES, story_entities - EVENT_ENTITY_NAMES)
    term_overlap = _overlap(set(enrichment.keywords), story_keywords)
    title_overlap = _overlap(tokenize(enrichment.title_en), tokenize(story["title_en"]))
    story_topics = match_topics(" ".join([story["title_en"], *story_keywords]))
    topics = match_topics(" ".join([enrichment.title_en, *enrichment.keywords]))
    topic_overlap = topics & story_topics
    event_overlap = {topic for topic in topic_overlap if topic.startswith("event:")}
    specific_overlap = {topic for topic in topic_overlap if not topic.startswith("event:")}
    story_events = {topic for topic in story_topics if topic.startswith("event:")}
    incoming_events = {topic for topic in topics if topic.startswith("event:")}
    score = entity_overlap * 0.35 + title_overlap * 0.30 + term_overlap * 0.20 + min(len(topic_overlap), 2) * 0.075
    if _same_specific_title(enrichment.title_en, story["title_en"]) and entity_overlap >= 0.20:
        return "SAME_STORY", 1.0
    # Historic Stories can predate an alias being added to their stored JSON.
    # For this narrow observed-phrase guard, recover entities from the title
    # without changing the broader matcher or rewriting historical rows.
    guard_story_entities = story_entities | {
        entity.normalized_name for entity in _find_entities(story["title_en"])
    }
    shared_entities = (entities & guard_story_entities) - EVENT_ENTITY_NAMES
    if (
        len(shared_entities) >= 2
        and title_overlap >= 0.30
        and any(
            phrase in enrichment.title_en.casefold()
            and phrase in story["title_en"].casefold()
            for phrase in OBSERVED_SHARED_PHRASES
        )
    ):
        return "SAME_STORY", 0.99
    if not entity_overlap and not topic_overlap:
        return "UNRELATED", 0.0
    if _is_broad_title(enrichment.title_en) or _is_broad_title(story["title_en"]):
        return "RELATED_STORY", score
    # A missing event label is weaker evidence than two different event labels.
    if story_events and incoming_events and not event_overlap:
        return "RELATED_STORY" if subject_overlap >= 0.20 and specific_overlap else "UNRELATED", score

    # Keep opposite claims visible instead of silently choosing one.
    left_polarity = _polarity(enrichment.title_en)
    right_polarity = _polarity(story["title_en"])
    if (event_overlap or specific_overlap) and left_polarity is not None and right_polarity is not None and left_polarity != right_polarity:
        if title_overlap >= 0.15 or event_overlap:
            return "CONTRADICTING_CLAIM", score

    # Shared team/driver names alone describe a topic, not an event. Require
    # a concrete event or topic plus enough title/entity agreement to mutate.
    strong_signal = bool(event_overlap or specific_overlap)
    if event_overlap and not specific_overlap:
        return "RELATED_STORY", score
    if event_overlap and specific_overlap and subject_overlap >= 0.20 and 0.07 <= title_overlap < 0.18:
        return "NEW_DEVELOPMENT", score
    if strong_signal and title_overlap >= 0.18 and (subject_overlap >= 0.20 or (not event_overlap and specific_overlap)):
        unique_topic = specific_overlap & {
            "topic:drive-to-survive", "topic:radio", "topic:crash", "topic:kart-race",
        }
        if title_overlap >= 0.28 or (subject_overlap >= 0.50 and title_overlap >= 0.22) or unique_topic:
            return "SAME_STORY", score
        return "NEW_DEVELOPMENT", score

    # RELATED_STORY is deliberately non-mutating in attach_content.
    if (event_overlap or entity_overlap >= 0.20) and (title_overlap >= 0.07 or specific_overlap or entity_overlap >= 0.20):
        return "RELATED_STORY", score
    return "UNRELATED", 0.0


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def _story_status(source_tier: str, source_count: int, relationship: str = "") -> str:
    if relationship == "OFFICIAL_CONFIRMATION":
        return "CONFIRMED"
    if source_tier == "OFFICIAL":
        return "OFFICIAL"
    return "MULTI_SOURCE" if source_count > 1 else "REPORTED"


def _should_replace_story_display(
    connection: Any,
    story_id: str,
    event_type: str,
    incoming_confirmation: str,
) -> bool:
    if event_type in {"DENIAL", "CONTRADICTION"} or incoming_confirmation == "CONFIRMED":
        return True
    return connection.execute(
        "SELECT 1 FROM claims WHERE story_id=? AND confirmation='CONFIRMED' LIMIT 1",
        (story_id,),
    ).fetchone() is None


def _has_marker(text: str, markers: tuple[str, ...]) -> bool:
    lowered = text.casefold()
    return any(re.search(rf"(?<!\w){re.escape(marker)}(?!\w)", lowered) for marker in markers)


def event_relationship(enrichment: Enrichment, story: Any, source_tier: str, relationship: str) -> str:
    """Map a conservative match to a timeline-aware relationship."""
    title = enrichment.title_en
    if relationship == "CONTRADICTING_CLAIM":
        return "DENIAL" if _has_marker(title, ("deny", "denies", "denied", "reject", "rejects", "rejected")) else "CONTRADICTION"
    if relationship not in {"SAME_STORY", "NEW_DEVELOPMENT"}:
        return relationship
    if _has_marker(title, ("deny", "denies", "denied", "reject", "rejects", "rejected")):
        return "DENIAL"
    if source_tier == "OFFICIAL" and enrichment.claim.confirmation == "CONFIRMED":
        return "OFFICIAL_CONFIRMATION"
    if relationship == "NEW_DEVELOPMENT" and enrichment.claim.confirmation == "CONFIRMED":
        return "CONFIRMATION"
    if relationship == "NEW_DEVELOPMENT":
        return "UPDATE"
    if _has_marker(title, ("analysis", "opinion", "commentary", "explains", "why")):
        return "COMMENTARY"
    if _has_marker(title, ("background", "history", "previously")):
        return "BACKGROUND"
    return "BACKGROUND"


def _event_significance(event_type: str) -> str:
    return EVENT_SIGNIFICANCE.get(event_type, "MINOR")


def _insert_event(
    connection: Any,
    story_id: str,
    content_id: str,
    event_type: str,
    title_zh: str,
    description_zh: str,
    body_en: str,
    occurred_at: Optional[str],
    significance: Optional[str] = None,
) -> bool:
    existing = connection.execute(
        "SELECT id, supporting_content_ids_json FROM story_events "
        "WHERE story_id=? AND event_type=? AND title_zh=? AND body_en=? LIMIT 1",
        (story_id, event_type, title_zh, body_en),
    ).fetchone()
    if existing:
        supporting_ids = sorted(set(_load(existing["supporting_content_ids_json"])) | {content_id})
        connection.execute(
            "UPDATE story_events SET supporting_content_ids_json=? WHERE id=?",
            (_json(supporting_ids), existing["id"]),
        )
        return False
    connection.execute(
        """INSERT INTO story_events
        (id, story_id, content_id, event_type, body_en, body_zh, occurred_at, created_at,
         significance, title_zh, description_zh, supporting_content_ids_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            _new_id("event"), story_id, content_id, event_type, body_en, description_zh,
            occurred_at, iso(), significance or _event_significance(event_type), title_zh,
            description_zh, _json([content_id]),
        ),
    )
    return True


def _create_event(connection: Any, story_id: str, content_id: str, enrichment: Enrichment, event_type: str, occurred_at: Optional[str]) -> bool:
    return _insert_event(
        connection,
        story_id,
        content_id,
        event_type,
        enrichment.title_zh or enrichment.title_en,
        enrichment.summary_zh or enrichment.summary_en,
        enrichment.claim.text,
        occurred_at,
    )


def _ensure_first_report_event(connection: Any, story_id: str) -> bool:
    existing = connection.execute(
        "SELECT 1 FROM story_events WHERE story_id=? AND event_type='FIRST_REPORT' LIMIT 1",
        (story_id,),
    ).fetchone()
    if existing:
        return False
    row = connection.execute(
        """SELECT c.*, sc.is_first_report FROM contents c
           JOIN story_contents sc ON sc.content_id=c.id
           WHERE sc.story_id=? ORDER BY sc.is_first_report DESC, COALESCE(c.published_at, c.fetched_at) ASC LIMIT 1""",
        (story_id,),
    ).fetchone()
    if row is None:
        return False
    data = json.loads(row["enrichment_json"] or "{}")
    claim = data.get("claim") or {}
    return _insert_event(
        connection,
        story_id,
        row["id"],
        "FIRST_REPORT",
        data.get("title_zh") or row["title"],
        data.get("summary_zh") or row["content"],
        claim.get("text") or row["title"],
        row["published_at"] or row["fetched_at"],
    )


def attach_content(connection: Any, content: Any, enrichment: Enrichment, source_tier: str) -> dict[str, Any]:
    candidates = connection.execute(
        "SELECT * FROM stories WHERE last_updated_at >= datetime('now', '-14 days') ORDER BY last_updated_at DESC LIMIT 100"
    ).fetchall()
    relationship = "UNRELATED"
    confidence = 0.0
    selected = None
    for candidate in candidates:
        relation, score = classify(enrichment, candidate)
        if score > confidence and relation in {"SAME_STORY", "NEW_DEVELOPMENT", "CONTRADICTING_CLAIM"}:
            selected, relationship, confidence = candidate, relation, score

    now = iso()
    occurred_at = content["published_at"] or content["fetched_at"]
    event_type = "FIRST_REPORT"
    if selected is None:
        story_id = _new_id("story")
        connection.execute(
            """INSERT INTO stories
            (id, title_en, title_zh, summary_en, summary_zh, status, category,
             importance_score, first_seen_at, last_updated_at, source_count,
             velocity, keywords_json, entities_json, claims_json, created_at, updated_at,
             story_type, timeline_enabled, body_zh, body_generated_at, body_version,
             body_provider_status, body_coverage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?, ?, ?, ?, ?,
                    'STANDALONE', 0, '', NULL, 'story_body.v1', 'heuristic', 'RSS_ONLY')""",
            (
                story_id, enrichment.title_en, enrichment.title_zh,
                enrichment.summary_en, enrichment.summary_zh,
                _story_status(source_tier, 1), enrichment.category, 0.5,
                occurred_at, occurred_at, _json(enrichment.keywords),
                _json([entity.normalized_name for entity in enrichment.entities]),
                _json([enrichment.claim.model_dump(mode="json")]), now, now,
            ),
        )
        is_first = 1
    else:
        story_id = selected["id"]
        is_first = 0
        event_type = event_relationship(enrichment, selected, source_tier, relationship)
        event_added = False
        if event_type in TIMELINE_RELATIONSHIPS:
            _ensure_first_report_event(connection, story_id)
            event_added = _create_event(connection, story_id, content["id"], enrichment, event_type, occurred_at)
        is_event = int(event_type in TIMELINE_RELATIONSHIPS)
        replace_display = int(
            is_event
            and _should_replace_story_display(
                connection, story_id, event_type, enrichment.claim.confirmation
            )
        )
        connection.execute(
            """UPDATE stories SET last_updated_at=?, updated_at=?, velocity=velocity+?,
            title_en=CASE WHEN ? THEN ? ELSE title_en END,
            title_zh=CASE WHEN ? THEN ? ELSE title_zh END,
            summary_en=CASE WHEN ? THEN ? ELSE summary_en END,
            summary_zh=CASE WHEN ? THEN ? ELSE summary_zh END,
            story_type=CASE WHEN ? THEN 'DEVELOPING' ELSE story_type END,
            timeline_enabled=CASE WHEN ? THEN 1 ELSE timeline_enabled END
            WHERE id=?""",
            (
                occurred_at, now, 1 if event_added else 0,
                replace_display, enrichment.title_en,
                replace_display, enrichment.title_zh,
                replace_display, enrichment.summary_en,
                replace_display, enrichment.summary_zh,
                is_event, is_event, story_id,
            ),
        )

    relationship_to_store = event_type if selected else "FIRST_REPORT"
    connection.execute(
        """INSERT INTO story_contents
        (story_id, content_id, relationship, is_primary_source, is_first_report, added_at)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (story_id, content["id"], relationship_to_store, 1 if is_first else 0, is_first, now),
    )
    for entity in enrichment.entities:
        entity_id = _new_id("entity")
        connection.execute(
            """INSERT INTO entities(id, name, normalized_name, type) VALUES (?, ?, ?, ?)
               ON CONFLICT(normalized_name, type) DO NOTHING""",
            (entity_id, entity.name, entity.normalized_name, entity.type),
        )
        row = connection.execute(
            "SELECT id FROM entities WHERE normalized_name=? AND type=?",
            (entity.normalized_name, entity.type),
        ).fetchone()
        if row:
            connection.execute(
                "INSERT OR IGNORE INTO content_entities(content_id, entity_id) VALUES (?, ?)",
                (content["id"], row["id"]),
            )
            connection.execute(
                "INSERT OR IGNORE INTO story_entities(story_id, entity_id) VALUES (?, ?)",
                (story_id, row["id"]),
            )
    current = connection.execute(
        "SELECT keywords_json, entities_json FROM stories WHERE id=?",
        (story_id,),
    ).fetchone()
    connection.execute(
        "UPDATE stories SET keywords_json=?, entities_json=? WHERE id=?",
        (
            _json(sorted(set(_load(current["keywords_json"])) | set(enrichment.keywords))),
            _json(sorted(set(_load(current["entities_json"])) | {entity.normalized_name for entity in enrichment.entities})),
            story_id,
        ),
    )
    claim = enrichment.claim
    connection.execute(
        """INSERT INTO claims
        (id, content_id, story_id, text, subject, action, event, certainty, confirmation, payload_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            _new_id("claim"), content["id"], story_id, claim.text, claim.subject,
            claim.action, claim.event, claim.certainty, claim.confirmation,
            _json(claim.model_dump(mode="json")),
        ),
    )
    source_count = connection.execute(
        "SELECT COUNT(DISTINCT source_id) AS count FROM contents JOIN story_contents ON contents.id=story_contents.content_id WHERE story_id=?",
        (story_id,),
    ).fetchone()["count"]
    has_official_source = connection.execute(
        """SELECT 1 FROM story_contents sc
           JOIN contents c ON c.id=sc.content_id
           JOIN sources s ON s.id=c.source_id
           WHERE sc.story_id=? AND s.tier='OFFICIAL' LIMIT 1""",
        (story_id,),
    ).fetchone() is not None
    connection.execute(
        "UPDATE stories SET source_count=?, status=?, updated_at=? WHERE id=?",
        (
            source_count,
            _story_status("OFFICIAL" if has_official_source else source_tier, source_count, relationship_to_store),
            now,
            story_id,
        ),
    )
    return {
        "story_id": story_id,
        "relationship": relationship_to_store,
        "confidence": round(confidence, 3),
        "timeline_enabled": bool(event_type in TIMELINE_RELATIONSHIPS) if selected else False,
    }
