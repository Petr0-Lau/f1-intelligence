from __future__ import annotations

import json

from backend import model_test
from backend.sources.article import FullTextResult
from backend.sources.base import RawContent


def _raw() -> RawContent:
    return RawContent(
        source_id="model-test-rss",
        source_name="Test RSS",
        source_type="rss",
        external_id="article-1",
        url="https://news.example/article",
        canonical_url="https://news.example/article",
        title="Ferrari reports a new floor test at Monza",
        content="RSS excerpt",
        author=None,
        language="en",
        published_at="2026-08-28T00:00:00+00:00",
        discovered_at="2026-08-28T00:00:00+00:00",
        fetched_at="2026-08-28T00:00:00+00:00",
    )


def test_model_test_compares_configured_profiles_without_exposing_keys(monkeypatch):
    monkeypatch.setenv(
        "MODEL_TEST_PROVIDERS_JSON",
        json.dumps([
            {
                "id": "alpha",
                "name": "Alpha",
                "provider": "openai-compatible",
                "api_key": "alpha-secret",
                "base_url": "https://alpha.example/v1",
                "model": "alpha-model",
            },
            {
                "id": "beta",
                "name": "Beta",
                "provider": "minimax",
                "api_key": "beta-secret",
                "base_url": "https://beta.example/v1",
                "model": "beta-model",
                "json_mode": False,
            },
        ]),
    )
    monkeypatch.setattr(model_test, "_validate_public_url", lambda value: value)
    monkeypatch.setattr(model_test, "fetch", lambda _source: [_raw()])
    monkeypatch.setattr(
        model_test,
        "fetch_fulltext",
        lambda _url: FullTextResult(
            text="The full article body says Ferrari tested a new floor at Monza.",
            status="AVAILABLE",
            fetched_at="2026-08-28T00:00:00+00:00",
        ),
    )
    calls = []

    def fake_request(settings, prompt):
        calls.append((settings.model, settings.api_key, settings.json_mode, prompt))
        output = {
            "analysis": {
                "summary": f"{settings.model} summary",
                "key_facts": ["Ferrari tested a new floor."],
                "entities": ["Ferrari", "Monza"],
                "certainty": "报道提到，仍需进一步确认。",
                "implications": ["可能影响赛车表现。"],
                "open_questions": ["是否会用于比赛？"],
            },
            "translation": "法拉利在蒙扎测试了新的赛车底板。",
            "rewrite": "法拉利在蒙扎进行了一次新的底板测试，具体比赛安排仍待确认。",
        }
        return {"choices": [{"message": {"content": json.dumps(output, ensure_ascii=False)}}]}

    monkeypatch.setattr(model_test, "_request", fake_request)
    result = model_test.run_model_test(
        "https://rss.example/feed",
        instruction="只列出事实和待确认问题。",
    )

    assert [item.id for item in result.providers] == ["alpha", "beta"]
    assert all(item.status == "success" for item in result.providers)
    assert result.providers[0].output.translation.startswith("法拉利")
    assert [call[1] for call in calls] == ["alpha-secret", "beta-secret"]
    assert calls[1][2] is False
    assert "只列出事实和待确认问题。" in calls[0][3]
    assert "The full article body" in calls[0][3]
    public = model_test.public_profiles()
    assert public[0]["configured"] is True
    assert all("api_key" not in profile for profile in public)
    assert "alpha-secret" not in result.model_dump_json()
    assert "beta-secret" not in result.model_dump_json()


def test_model_test_keeps_one_provider_failure_visible(monkeypatch):
    monkeypatch.setenv(
        "MODEL_TEST_PROVIDERS_JSON",
        json.dumps([
            {"id": "ok", "name": "OK", "provider": "test", "api_key": "ok-secret", "base_url": "https://ok.example/v1", "model": "ok-model"},
            {"id": "bad", "name": "Bad", "provider": "test", "api_key": "bad-secret", "base_url": "https://bad.example/v1", "model": "bad-model"},
        ]),
    )
    monkeypatch.setattr(model_test, "_validate_public_url", lambda value: value)
    monkeypatch.setattr(model_test, "fetch", lambda _source: [_raw()])
    monkeypatch.setattr(model_test, "fetch_fulltext", lambda _url: FullTextResult("Full body", "AVAILABLE", "now"))

    def fake_request(settings, _prompt):
        if settings.model == "bad-model":
            return {"choices": [{"message": {"content": "not-json"}}]}
        output = {
            "analysis": {"summary": "ok", "key_facts": [], "entities": [], "certainty": "ok", "implications": [], "open_questions": []},
            "translation": "译文",
            "rewrite": "改写",
        }
        return {"choices": [{"message": {"content": json.dumps(output)}}]}

    monkeypatch.setattr(model_test, "_request", fake_request)
    result = model_test.run_model_test("https://rss.example/feed")

    assert [item.status for item in result.providers] == ["success", "error"]
    assert result.providers[1].error
