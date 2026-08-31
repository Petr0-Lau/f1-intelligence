from types import SimpleNamespace

from backend.sources.agent_reach import fetch
from backend.sources.base import SourceConfig


def test_agent_reach_twitter_json_becomes_raw_content(monkeypatch):
    payload = (
        '{"ok":true,"schema_version":"1","data":[{'
        '"id":"123","text":"Ferrari will test a new front wing",'
        '"author":{"screenName":"f1reporter","name":"F1 Reporter"},'
        '"createdAtISO":"2026-08-29T01:02:03Z","lang":"en",'
        '"metrics":{"likes":4},"isRetweet":false}]}'
    )

    def fake_run(command, **kwargs):
        assert command == ["twitter", "user-posts", "f1reporter", "--max", "20", "--json"]
        assert kwargs["check"] is False
        return SimpleNamespace(returncode=0, stdout=payload, stderr="")

    monkeypatch.setattr("backend.sources.agent_reach.subprocess.run", fake_run)
    source = SourceConfig(
        "x-f1reporter", "X @f1reporter", "twitter", "https://x.com/f1reporter",
        "https://x.com/f1reporter", "en", "GLOBAL", "SPECIALIST_MEDIA",
        requires_auth=True, metadata={"handle": "f1reporter"},
    )

    items = fetch(source)

    assert len(items) == 1
    assert items[0].external_id == "123"
    assert items[0].canonical_url == "https://x.com/f1reporter/status/123"
    assert items[0].author == "@f1reporter"
    assert items[0].fulltext_status == "AVAILABLE"
    assert items[0].metadata["platform"] == "x"


def test_agent_reach_error_envelope_is_rejected(monkeypatch):
    monkeypatch.setattr(
        "backend.sources.agent_reach.subprocess.run",
        lambda *_args, **_kwargs: SimpleNamespace(
            returncode=0,
            stdout='{"ok":false,"error":{"code":"not_authenticated","message":"login required"}}',
            stderr="",
        ),
    )
    source = SourceConfig(
        "x-f1reporter", "X @f1reporter", "twitter", "https://x.com/f1reporter",
        "https://x.com/f1reporter", "en", "GLOBAL", "SPECIALIST_MEDIA",
        requires_auth=True, metadata={"handle": "f1reporter"},
    )

    try:
        fetch(source)
    except ValueError as exc:
        assert "not_authenticated" in str(exc)
    else:
        raise AssertionError("expected Agent-Reach error")
