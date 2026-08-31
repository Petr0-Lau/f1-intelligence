import sqlite3

from backend.dedupe_benchmark import guard_eligibility, run_replay, split_groups


def _db():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(
        """CREATE TABLE contents (id TEXT PRIMARY KEY, source_id TEXT, title TEXT);
           CREATE TABLE story_contents (content_id TEXT, story_id TEXT);
           CREATE TABLE sources (id TEXT PRIMARY KEY);"""
    )
    return connection


def _insert(connection, content_id, source_id, story_id, title):
    connection.execute("INSERT INTO contents VALUES (?, ?, ?)", (content_id, source_id, title))
    connection.execute("INSERT INTO story_contents VALUES (?, ?)", (content_id, story_id))
    connection.execute("INSERT OR IGNORE INTO sources VALUES (?)", (source_id,))


def test_split_groups_requires_two_sources_and_two_stories():
    connection = _db()
    title = "mercedes confirms kimi antonelli grid penalty for italian gp"
    _insert(connection, "c1", "s1", "story-1", title)
    _insert(connection, "c2", "s1", "story-2", title)  # one source only
    assert split_groups(connection, min_length=5) == []

    _insert(connection, "c3", "s2", "story-2", title)
    groups = split_groups(connection, min_length=5)
    assert len(groups) == 1
    assert groups[0]["sources"] == 2
    assert groups[0]["stories"] == 2


def test_guard_eligible_exact_title_merges_as_same_story():
    connection = _db()
    title = "mercedes confirms kimi antonelli grid penalty for italian gp"
    _insert(connection, "c1", "s1", "story-1", title)
    _insert(connection, "c2", "s2", "story-2", title)

    result = run_replay(connection, min_length=5)
    pair = result["pairs"][0]
    assert pair["guard_eligible"] is True
    assert pair["relationship"] == "SAME_STORY"
    assert result["guard"]["eligible"] == 1


def test_guard_rejects_fia_only_shared_entity_but_classify_still_merges():
    # Measured discrepancy documented for ISSUE-009: the DEDUP_BENCHMARK guard
    # requires a non-FIA entity, while classify()'s strong-signal path still
    # merges an exact FIA-only title.
    connection = _db()
    title = "fia confirms no fresh aduo upgrades after second review"
    _insert(connection, "c1", "s1", "story-1", title)
    _insert(connection, "c2", "s2", "story-2", title)

    result = run_replay(connection, min_length=5)
    pair = result["pairs"][0]
    assert pair["guard_eligible"] is False
    assert pair["guard_reason"] == "no_shared_entity"
    assert pair["relationship"] == "SAME_STORY"


def test_guard_rejects_short_title_pair():
    connection = _db()
    title = "verstappen f1 crash"
    _insert(connection, "c1", "s1", "story-1", title)
    _insert(connection, "c2", "s2", "story-2", title)

    result = run_replay(connection, min_length=5)
    assert result["pairs"][0]["guard_reason"] == "short_title"


def test_guard_rejects_punctuation_mismatch_even_when_grouped_equal():
    connection = _db()
    left = "mercedes confirms kimi antonelli's grid penalty for italian gp"
    right = "mercedes confirms kimi antonelli\u2019s grid penalty for italian gp"
    _insert(connection, "c1", "s1", "story-1", left)
    _insert(connection, "c2", "s2", "story-2", right)

    result = run_replay(connection, min_length=5)
    assert result["groups"] == 1  # grouping normalization equates the quotes
    assert result["pairs"][0]["guard_reason"] == "title_mismatch"


def test_guard_eligibility_pure_function():
    title = "mercedes confirms kimi antonelli grid penalty for italian gp"
    entities = {"mercedes", "italian grand prix", "kimi antonelli"}
    assert guard_eligibility(title, title, entities, entities) == (True, None)
    assert guard_eligibility(title, title, {"fia"}, {"fia"}) == (False, "no_shared_entity")
    assert guard_eligibility("f1 crash", "f1 crash", entities, entities) == (False, "short_title")
    assert guard_eligibility(
        "2026 dutch gp roundup all the news", "2026 dutch gp roundup all the news", entities, entities
    ) == (False, "broad_marker")