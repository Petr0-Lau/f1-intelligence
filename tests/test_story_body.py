from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from backend.ai.heuristic import enrich
from backend.db.core import connect, migrate
from backend.editorial import body_for_display
from backend.ingestion import _insert_content
from backend.sources.article import FullTextResult, _ArticleParser
from backend.sources.base import RawContent, SourceConfig, iso
from backend.stories.engine import attach_content


def _raw(source_id: str, title: str, url_suffix: str) -> RawContent:
    now = datetime.now(timezone.utc).isoformat()
    url = f"https://example.com/{url_suffix}"
    return RawContent(
        source_id, source_id, "rss", url_suffix, url, url, title, title,
        None, "en", now, now, now,
    )


def test_article_parser_keeps_article_blocks_and_drops_navigation():
    parser = _ArticleParser()
    parser.feed(
        "<nav><p>Navigation should not be retained.</p></nav>"
        "<article><h1>Headline</h1><p>First paragraph with enough detail.</p>"
        "<p>Second paragraph explains the event and its context.</p></article>"
    )
    assert "Navigation" not in parser.text()
    assert "Headline" in parser.text()
    assert "Second paragraph" in parser.text()


def test_standalone_story_gets_body_without_timeline(monkeypatch, tmp_path):
    import backend.ingestion as ingestion

    monkeypatch.setenv("F1_DB_PATH", str(tmp_path / "f1.db"))
    source = SourceConfig("test", "Test", "rss", "https://example.com", "https://example.com/feed", "en", "US", "SPECIALIST_MEDIA")
    raw = _raw("test", "Leclerc says Ferrari race pace was better than expected", "leclerc-pace")
    monkeypatch.setattr(ingestion, "SOURCES", (source,))
    monkeypatch.setattr(ingestion, "fetch", lambda _source: [raw])
    monkeypatch.setattr(
        ingestion,
        "fetch_fulltext",
        lambda _url: FullTextResult(
            "First paragraph with enough source detail about the race pace and the Ferrari car.\n\n"
            "Second paragraph adds context about the driver's comments after the session and the team response.",
            "AVAILABLE",
            iso(),
        ),
    )

    result = ingestion.ingest_all(use_ai=False)
    connection = sqlite3.connect(tmp_path / "f1.db")
    connection.row_factory = sqlite3.Row
    story = connection.execute("SELECT * FROM stories").fetchone()
    events = connection.execute("SELECT COUNT(*) AS count FROM story_events WHERE story_id=?", (story["id"],)).fetchone()["count"]
    content = connection.execute("SELECT * FROM contents").fetchone()
    connection.close()

    assert result["new_stories"] == 1
    assert story["story_type"] == "STANDALONE"
    assert story["timeline_enabled"] == 0
    assert story["body_zh"]
    assert "First paragraph" not in story["body_zh"]
    assert "当前使用本地回退表达" in story["body_zh"]
    assert story["body_zh"] != story["summary_zh"]
    assert story["body_coverage"] == "FULLTEXT"
    assert events == 0
    assert content["content_fulltext_status"] == "AVAILABLE"


def test_body_display_hides_source_language_heuristic_body():
    story = {
        "body_zh": "多来源信息将Ferrari与这一议题联系起来，目前较有把握的表述是：Lewis Hamilton reports a change.",
        "summary_zh": "刘易斯·汉密尔顿相关报道出现新进展。",
        "body_provider_status": "heuristic",
        "body_coverage": "FULLTEXT",
    }
    displayed = body_for_display(story)
    assert "Lewis Hamilton" not in displayed
    assert "当前使用本地回退表达" in displayed


def test_body_display_keeps_live_body():
    story = {
        "body_zh": "A live provider draft may contain English names.",
        "summary_zh": "F1相关报道出现新进展。",
        "body_provider_status": "live",
        "body_coverage": "FULLTEXT",
    }
    assert body_for_display(story) == story["body_zh"]


def test_ingestion_defers_x_sources_per_batch(monkeypatch, tmp_path):
    import backend.ingestion as ingestion

    monkeypatch.setenv("F1_DB_PATH", str(tmp_path / "f1.db"))
    monkeypatch.setenv("X_MAX_SOURCES_PER_BATCH", "3")
    sources = tuple(
        SourceConfig(
            f"x-{index}", f"X {index}", "twitter", "https://x.com", "https://x.com",
            "en", "GLOBAL", "SPECIALIST_MEDIA", metadata={"handle": f"handle{index}"},
        )
        for index in range(4)
    )
    calls = []
    monkeypatch.setattr(ingestion, "SOURCES", sources)
    monkeypatch.setattr(
        ingestion,
        "fetch_x_many",
        lambda selected: calls.append([source.id for source in selected]) or {source.id: [] for source in selected},
    )

    result = ingestion.ingest_all(use_ai=False)

    assert len(calls) == 1
    assert len(calls[0]) == 3
    assert result["sources"] == 3
    assert result["deferred_sources"] == ["x-3"]


def test_seed_sources_disables_stale_x_accounts_when_list_is_configured(tmp_path):
    import backend.ingestion as ingestion

    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    connection.execute(
        """INSERT INTO sources
           (id, name, type, homepage, feed_url, language, country, tier, enabled, health)
           VALUES ('x-old', 'Old X account', 'twitter', 'https://x.com', 'https://x.com',
                   'en', 'GLOBAL', 'SPECIALIST_MEDIA', 1, 'healthy')"""
    )
    list_source = SourceConfig(
        "x-f1-list", "F1 List", "twitter", "https://x.com/i/lists/1",
        "https://x.com/i/lists/1", "en", "GLOBAL", "SPECIALIST_MEDIA",
        metadata={"list_id": "1"},
    )
    original = ingestion.SOURCES
    ingestion.SOURCES = (list_source,)
    try:
        ingestion.seed_sources(connection)
    finally:
        ingestion.SOURCES = original
    old = connection.execute("SELECT enabled, health FROM sources WHERE id='x-old'").fetchone()
    current = connection.execute("SELECT enabled FROM sources WHERE id='x-f1-list'").fetchone()
    connection.close()

    assert old["enabled"] == 0
    assert old["health"] == "disabled"
    assert current["enabled"] == 1


def test_explicit_new_development_upgrades_story_and_adds_timeline(tmp_path):
    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    connection.row_factory = sqlite3.Row
    for source_id in ("one", "two"):
        connection.execute(
            """INSERT INTO sources
               (id, name, type, homepage, feed_url, language, country, tier, enabled)
               VALUES (?, ?, 'rss', 'https://example.com', 'https://example.com/feed', 'en', 'US', 'SPECIALIST_MEDIA', 1)""",
            (source_id, source_id),
        )
    first = _raw("one", "FIA condemns online abuse at F1 stewards following Colapinto's Dutch GP penalty", "first")
    second = _raw("two", "Social Media: FIA defends stewards after Colapinto fans' abuse | Formula 1", "second")
    first_content = _insert_content(connection, first)
    first_result = attach_content(connection, first_content, enrich(first, "SPECIALIST_MEDIA"), "SPECIALIST_MEDIA")
    second_content = _insert_content(connection, second)
    second_result = attach_content(connection, second_content, enrich(second, "SPECIALIST_MEDIA"), "SPECIALIST_MEDIA")
    story = connection.execute("SELECT * FROM stories WHERE id=?", (first_result["story_id"],)).fetchone()
    events = connection.execute(
        "SELECT event_type, significance FROM story_events WHERE story_id=? ORDER BY occurred_at",
        (first_result["story_id"],),
    ).fetchall()
    connection.close()

    assert second_result["story_id"] == first_result["story_id"]
    assert second_result["relationship"] == "UPDATE"
    assert story["story_type"] == "DEVELOPING"
    assert story["timeline_enabled"] == 1
    assert [event["event_type"] for event in events] == ["FIRST_REPORT", "UPDATE"]
    assert events[1]["significance"] == "NORMAL"


def test_unconfirmed_update_does_not_downgrade_official_story_display(monkeypatch, tmp_path):
    import backend.stories.engine as engine

    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    connection.row_factory = sqlite3.Row
    for source_id, tier in (("official", "OFFICIAL"), ("reporter", "TIER_2_MEDIA")):
        connection.execute(
            """INSERT INTO sources
               (id, name, type, homepage, feed_url, language, country, tier, enabled)
               VALUES (?, ?, 'rss', 'https://example.com', 'https://example.com/feed', 'en', 'US', ?, 1)""",
            (source_id, source_id, tier),
        )
    first = _raw("official", "Lando Norris discusses his contract extension with McLaren", "official")
    first_content = _insert_content(connection, first)
    first_result = attach_content(connection, first_content, enrich(first, "OFFICIAL"), "OFFICIAL")
    monkeypatch.setattr(engine, "classify", lambda *_args: ("NEW_DEVELOPMENT", 0.9))
    second = _raw("reporter", "Lando confirms interest before signing a new McLaren contract", "reporter")
    second_content = _insert_content(connection, second)
    second_result = attach_content(connection, second_content, enrich(second, "TIER_2_MEDIA"), "TIER_2_MEDIA")
    story = connection.execute(
        "SELECT summary_zh, status FROM stories WHERE id=?", (first_result["story_id"],)
    ).fetchone()
    connection.close()

    assert second_result["relationship"] == "UPDATE"
    assert "当前状态为已确认" in story["summary_zh"]
    assert story["status"] == "OFFICIAL"


def test_repeated_report_attaches_as_background_without_timeline(tmp_path):
    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    connection.row_factory = sqlite3.Row
    for source_id in ("one", "two"):
        connection.execute(
            """INSERT INTO sources
               (id, name, type, homepage, feed_url, language, country, tier, enabled)
               VALUES (?, ?, 'rss', 'https://example.com', 'https://example.com/feed', 'en', 'US', 'SPECIALIST_MEDIA', 1)""",
            (source_id, source_id),
        )
    title = "Ferrari confirms Charles Leclerc contract for 2027 in Formula 1"
    first = _raw("one", title, "first")
    second = _raw("two", title, "second")
    first_content = _insert_content(connection, first)
    first_result = attach_content(connection, first_content, enrich(first, "SPECIALIST_MEDIA"), "SPECIALIST_MEDIA")
    second_content = _insert_content(connection, second)
    second_result = attach_content(connection, second_content, enrich(second, "SPECIALIST_MEDIA"), "SPECIALIST_MEDIA")
    story = connection.execute("SELECT * FROM stories WHERE id=?", (first_result["story_id"],)).fetchone()
    event_count = connection.execute("SELECT COUNT(*) AS count FROM story_events WHERE story_id=?", (story["id"],)).fetchone()["count"]
    relation = connection.execute("SELECT relationship FROM story_contents WHERE content_id=?", (second_content["id"],)).fetchone()["relationship"]
    connection.close()

    assert second_result["story_id"] == first_result["story_id"]
    assert relation == "BACKGROUND"
    assert story["story_type"] == "STANDALONE"
    assert story["timeline_enabled"] == 0
    assert event_count == 0


def test_exact_long_title_with_shared_entity_attaches_without_topic_marker(tmp_path):
    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    connection.row_factory = sqlite3.Row
    for source_id in ("one", "two"):
        connection.execute(
            """INSERT INTO sources
               (id, name, type, homepage, feed_url, language, country, tier, enabled)
               VALUES (?, ?, 'rss', 'https://example.com', 'https://example.com/feed', 'en', 'US', 'SPECIALIST_MEDIA', 1)""",
            (source_id, source_id),
        )
    title = "Liam Lawson names most challenging aspect of super-sub Red Bull appearance"
    first = _raw("one", title, "lawson-one")
    second = _raw("two", title, "lawson-two")
    first_content = _insert_content(connection, first)
    first_result = attach_content(connection, first_content, enrich(first, "SPECIALIST_MEDIA"), "SPECIALIST_MEDIA")
    second_content = _insert_content(connection, second)
    second_result = attach_content(connection, second_content, enrich(second, "SPECIALIST_MEDIA"), "SPECIALIST_MEDIA")
    story = connection.execute("SELECT source_count, story_type FROM stories WHERE id=?", (first_result["story_id"],)).fetchone()
    connection.close()

    assert second_result["story_id"] == first_result["story_id"]
    assert second_result["relationship"] == "BACKGROUND"
    assert story["source_count"] == 2
    assert story["story_type"] == "STANDALONE"
