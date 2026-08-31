from __future__ import annotations

import json
import sqlite3

from backend.api import _hidden_non_f1_story_ids


def test_historic_feed_guard_hides_only_stories_with_exclusive_non_f1_evidence():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(
        """
        CREATE TABLE contents (id TEXT PRIMARY KEY, title TEXT, enrichment_json TEXT);
        CREATE TABLE story_contents (story_id TEXT, content_id TEXT);
        """
    )
    connection.executemany(
        "INSERT INTO contents VALUES (?, ?, ?)",
        [
            ("indy", "Palou wins the Indy title", json.dumps({"entities": []})),
            ("cross", "Tsunoda considers IndyCar as F1 options narrow", json.dumps({"entities": [{"normalized_name": "yuki tsunoda"}]})),
        ],
    )
    connection.executemany(
        "INSERT INTO story_contents VALUES (?, ?)",
        [("story-pure", "indy"), ("story-cross", "cross")],
    )
    assert _hidden_non_f1_story_ids(connection) == {"story-pure"}
    connection.close()
