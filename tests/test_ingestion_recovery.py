from __future__ import annotations

import sqlite3

from backend.db.core import connect, migrate
from backend.ingestion import _recover_unenriched_content


def test_recover_unenriched_content_attaches_relevant_story(tmp_path):
    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    connection.execute(
        """INSERT INTO sources
           (id, name, type, homepage, feed_url, language, country, tier, enabled)
           VALUES ('f1latam', 'F1LATAM', 'rss', 'https://example.com',
                   'https://example.com/feed', 'es', 'MX', 'SPECIALIST_MEDIA', 1)"""
    )
    connection.execute(
        """INSERT INTO contents
           (id, source_id, source_type, url, canonical_url, title, content,
            language, discovered_at, fetched_at, content_hash, relevant, enrichment_json)
           VALUES ('content-pending', 'f1latam', 'rss', 'https://example.com/f1',
                   'https://example.com/f1',
                   'Norris lidera la sesión por delante de Hamilton y Antonelli - GP de Hungría',
                   'Lando Norris marcó el mejor tiempo de la sesión de Fórmula 1.',
                   'es', '2026-08-28T18:56:23+00:00', '2026-08-28T18:56:23+00:00',
                   'hash-pending', NULL, '{}')"""
    )
    result = {
        "new_stories": 0,
        "relationships": {},
        "recovered_content": 0,
        "errors": [],
    }
    story_ids: set[str] = set()

    _recover_unenriched_content(connection, result, story_ids)

    content = connection.execute(
        "SELECT relevant, enrichment_json FROM contents WHERE id='content-pending'"
    ).fetchone()
    links = connection.execute(
        "SELECT COUNT(*) FROM story_contents WHERE content_id='content-pending'"
    ).fetchone()[0]
    connection.close()

    assert content["relevant"] == 1
    assert content["enrichment_json"] != "{}"
    assert links == 1
    assert result["recovered_content"] == 1
    assert result["errors"] == []
