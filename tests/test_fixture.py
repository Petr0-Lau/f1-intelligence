import json
from pathlib import Path

from backend.ai.heuristic import enrich
from backend.sources.base import RawContent
from backend.sources.registry import SOURCES
from backend.stories.engine import classify


def test_story_matching_fixture_has_reviewed_cases():
    data = json.loads(Path("tests/fixtures/story_matching.json").read_text(encoding="utf-8"))
    cases = data["cases"]
    assert len(cases) >= 36
    assert len({case["id"] for case in cases}) == len(cases)
    labels = {
        label
        for case in cases
        for label in (case["expected"] if isinstance(case["expected"], list) else [case["expected"]])
    }
    assert labels >= {
        "SAME_STORY", "NEW_DEVELOPMENT", "RELATED_STORY", "UNRELATED"
    }


def test_story_matching_fixture_matches_reviewed_labels():
    data = json.loads(Path("tests/fixtures/story_matching.json").read_text(encoding="utf-8"))
    for case in data["cases"]:
        def raw(title, suffix):
            url = f"https://fixture.invalid/{suffix}"
            return RawContent("fixture", "Fixture", "rss", suffix, url, url, title, title, None, "en", None, "now", "now", "now")

        left = enrich(raw(case["left"], f"{case['id']}-left"), "SPECIALIST_MEDIA")
        right = enrich(raw(case["right"], f"{case['id']}-right"), "SPECIALIST_MEDIA")
        story = {
            "title_en": left.title_en,
            "entities_json": json.dumps([entity.normalized_name for entity in left.entities]),
            "keywords_json": json.dumps(left.keywords),
        }
        relationship, _ = classify(right, story)
        expected = case["expected"] if isinstance(case["expected"], list) else [case["expected"]]
        assert relationship in expected, f"{case['id']}: {relationship} not in {expected}"


def test_source_registry_stays_within_v1_range():
    assert 20 <= len(SOURCES) <= 40
    assert len({source.id for source in SOURCES}) == len(SOURCES)
    assert len({source.feed_url for source in SOURCES}) == len(SOURCES)
