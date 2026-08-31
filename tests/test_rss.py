from __future__ import annotations

from email.message import Message

from backend.sources import rss
from backend.sources.base import SourceConfig
from backend.sources.normalize import canonicalize_url


class _Response:
    def __init__(self, body: bytes, status: int, content_type: str):
        self._body = body
        self.status = status
        self.headers = Message()
        self.headers["Content-Type"] = content_type

    def read(self, _limit: int) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def test_configured_json_fallback_converts_espn_articles(monkeypatch):
    payload = b'{"articles":[{"id":123,"headline":"F1 headline","description":"Short lead","published":"2026-08-31T07:00:00Z","byline":"ESPN","links":{"web":{"href":"https://www.espn.com/f1/story/_/id/123/f1-headline"}}}]}'
    responses = iter([
        _Response(b"", 202, "text/html"),
        _Response(payload, 200, "application/json"),
    ])
    monkeypatch.setattr(rss.urllib.request, "urlopen", lambda *_args, **_kwargs: next(responses))
    source = SourceConfig(
        id="espn-f1",
        name="ESPN F1",
        type="rss",
        homepage="https://www.espn.com/f1/",
        feed_url="https://www.espn.com/espn/rss/f1/news",
        language="en",
        country="US",
        tier="TIER_1_MEDIA",
        metadata={"json_feed_url": "https://site.api.espn.com/apis/site/v2/sports/racing/f1/news"},
    )

    items = rss.fetch(source)

    assert len(items) == 1
    assert items[0].external_id == "123"
    assert items[0].title == "F1 headline"
    assert items[0].content == "Short lead"
    assert items[0].metadata["format"] == "json"
    assert items[0].metadata["feed_url"] == source.feed_url


def test_empty_feed_error_keeps_transport_diagnostics(monkeypatch):
    monkeypatch.setattr(
        rss.urllib.request,
        "urlopen",
        lambda *_args, **_kwargs: _Response(b"", 202, "text/html; charset=utf-8"),
    )
    source = SourceConfig("test", "Test", "rss", "https://example.com", "https://example.com/feed", "en", "US", "SPECIALIST_MEDIA")

    try:
        rss.fetch(source)
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("expected empty-feed failure")

    assert "status=202" in message
    assert "content_type=text/html" in message
    assert "bytes=0" in message


def test_canonicalize_escapes_spaces_in_source_paths():
    assert canonicalize_url("https://www.espn.com/f1/story/_/id/123/max verstappen") == (
        "https://www.espn.com/f1/story/_/id/123/max%20verstappen"
    )
