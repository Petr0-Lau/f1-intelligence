import asyncio
import sys
from types import ModuleType, SimpleNamespace
import time

import pytest

from backend.db.core import connect, migrate
from backend.ingestion import _insert_content
from backend.sources.base import RawContent, SourceConfig
from backend.sources.x_reader import TwikitXReader, XReaderError, XReaderRouter, normalize_tweet


def _source(**metadata):
    return SourceConfig(
        "x-test", "X test", "twitter", "https://x.com/test", "https://x.com/test",
        "en", "GLOBAL", "SPECIALIST_MEDIA", metadata=metadata,
    )


def test_twikit_tweet_is_normalized_without_business_raw_dependency():
    tweet = SimpleNamespace(
        id="123",
        full_text="Ferrari tests a new wing",
        text="Ferrari tests a new wing",
        lang="en",
        created_at="Sat Aug 29 01:02:03 +0000 2026",
        in_reply_to=None,
        favorite_count=4,
        retweet_count=2,
        reply_count=1,
        quote_count=0,
        view_count=100,
        urls=[],
        user=SimpleNamespace(id="9", screen_name="f1reporter", name="F1 Reporter"),
        media=[SimpleNamespace(type="photo", media_url="https://pbs.twimg.com/1.jpg", media_url_https="https://pbs.twimg.com/1.jpg")],
        quote=None,
        retweeted_tweet=None,
        _data={"rest_id": "123", "legacy": {"full_text": "Ferrari tests a new wing"}},
    )

    raw = normalize_tweet(tweet, _source(handle="f1reporter"), "twikit")

    assert raw.external_id == "123"
    assert raw.author == "@f1reporter"
    assert raw.published_at == "2026-08-29T01:02:03+00:00"
    assert raw.metadata["tweet_id"] == "123"
    assert raw.metadata["images"] == ["https://pbs.twimg.com/1.jpg"]
    assert raw.metadata["raw_source"]["rest_id"] == "123"


class _FakeReader:
    def __init__(self, failures=0):
        self.failures = failures
        self.fetch_calls = 0
        self.health_calls = 0

    def fetch(self, source):
        self.fetch_calls += 1
        if self.fetch_calls <= self.failures:
            raise XReaderError("rate_limit")
        return []

    def health_check(self, source):
        self.health_calls += 1
        return self.fetch_calls > self.failures


class _FailingFallback(_FakeReader):
    def fetch(self, source):
        self.fetch_calls += 1
        raise XReaderError("fallback_failed")


class _BatchReader(_FakeReader):
    def fetch_many(self, sources):
        self.fetch_calls += 1
        return {source.id: [] for source in sources}


def test_router_switches_after_threshold_and_recovers(monkeypatch):
    primary = _FakeReader(failures=2)
    fallback = _FakeReader()
    router = XReaderRouter(primary, fallback)
    monkeypatch.setenv("X_PRIMARY_FAILURE_THRESHOLD", "2")
    monkeypatch.setenv("X_PRIMARY_RETRIES", "0")
    monkeypatch.setattr("backend.sources.x_reader.time.sleep", lambda _seconds: None)

    with pytest.raises(XReaderError):
        router.fetch(_source(handle="f1reporter"))
    assert router.status()["consecutive_failures"] == 1

    assert router.fetch(_source(handle="f1reporter")) == []
    assert fallback.fetch_calls == 1
    assert router.status()["active_provider"] == "agent-reach"
    router._unhealthy_until = time.monotonic() + 60
    assert not router.status()["cooldown_until"].startswith("1970-")

    primary.failures = 0
    router._unhealthy_until = time.monotonic() - 1
    assert router.fetch(_source(handle="f1reporter")) == []
    assert primary.health_calls == 1
    assert router.status()["active_provider"] == "twikit"


def test_router_does_not_repeat_a_failed_fallback_during_cooldown(monkeypatch):
    primary = _FakeReader(failures=1)
    fallback = _FailingFallback()
    router = XReaderRouter(primary, fallback)
    monkeypatch.setenv("X_PRIMARY_FAILURE_THRESHOLD", "1")
    monkeypatch.setenv("X_PRIMARY_RETRIES", "0")
    monkeypatch.setenv("X_PRIMARY_COOLDOWN_SECONDS", "60")

    with pytest.raises(XReaderError, match="fallback_failed"):
        router.fetch(_source(handle="f1reporter"))
    with pytest.raises(XReaderError, match="fallback_unavailable"):
        router.fetch(_source(handle="f1reporter"))
    assert fallback.fetch_calls == 1


def test_router_fetch_many_reuses_primary_batch_and_preserves_results(monkeypatch):
    primary = _BatchReader()
    router = XReaderRouter(primary, _FakeReader())
    first = _source(handle="first")
    second = SourceConfig(
        "x-test-2", "X test 2", "twitter", "https://x.com/test-2", "https://x.com/test-2",
        "en", "GLOBAL", "SPECIALIST_MEDIA", metadata={"handle": "second"},
    )
    sources = [first, second]
    results = router.fetch_many(sources)

    assert results == {"x-test": [], "x-test-2": []}
    assert primary.fetch_calls == 1


class _ListGql:
    def __init__(self, timeline_error="status: 404"):
        self.timeline_error = timeline_error
        self.list_calls = 0
        self.member_calls = 0
        self.user_calls = []

    async def list_latest_tweets_timeline(self, *_args):
        self.list_calls += 1
        raise RuntimeError(self.timeline_error)

    async def list_members(self, *_args):
        self.member_calls += 1
        return {
            "entries": [
                {
                    "entryId": "user-a",
                    "content": {"itemContent": {"user_results": {"result": {
                        "rest_id": "a", "legacy": {"screen_name": "a"}
                    }}}},
                },
                {
                    "entryId": "user-b",
                    "content": {"itemContent": {"user_results": {"result": {
                        "rest_id": "b", "legacy": {"screen_name": "b"}
                    }}}},
                },
            ],
        }, None

    async def user_tweets(self, user_id, *_args):
        self.user_calls.append(user_id)
        return {"instructions": [{"entries": [{"entryId": f"tweet-{user_id}"}]}]}, None


class _ListClient:
    def __init__(self, gql):
        self.gql = gql


def test_list_404_rotates_cached_members_without_bypassing_rate_limits(monkeypatch):
    fake_utils = ModuleType("twikit.utils")
    fake_utils.find_dict = lambda value, key, _find_one=True: [value[key]] if key in value else []
    monkeypatch.setitem(sys.modules, "twikit.utils", fake_utils)
    monkeypatch.setattr(
        "backend.sources.x_reader._parse_twikit_tweets",
        lambda _client, entries: [item["entryId"] for item in entries],
    )
    gql = _ListGql()
    reader = TwikitXReader()
    client = _ListClient(gql)

    # The obsolete List timeline is tried once; its replacement only caches
    # members in that poll, avoiding a third GraphQL call at the rate limit.
    assert asyncio.run(reader._list_tweets(client, "list", 3)) == []
    assert gql.list_calls == 1
    assert gql.member_calls == 1
    assert gql.user_calls == []

    assert asyncio.run(reader._list_tweets(client, "list", 3)) == ["tweet-a"]
    assert asyncio.run(reader._list_tweets(client, "list", 3)) == ["tweet-b"]
    assert gql.member_calls == 1
    assert gql.user_calls == ["a", "b"]


def test_list_rate_limit_is_not_replaced_with_member_requests(monkeypatch):
    fake_utils = ModuleType("twikit.utils")
    monkeypatch.setitem(sys.modules, "twikit.utils", fake_utils)
    gql = _ListGql(timeline_error="status: 429")

    with pytest.raises(RuntimeError, match="429"):
        asyncio.run(TwikitXReader()._list_tweets(_ListClient(gql), "list", 3))
    assert gql.member_calls == 0


def test_list_rotation_tracks_full_list_freshness(monkeypatch):
    fake_utils = ModuleType("twikit.utils")
    fake_utils.find_dict = lambda value, key, _find_one=True: [value[key]] if key in value else []
    monkeypatch.setitem(sys.modules, "twikit.utils", fake_utils)
    monkeypatch.setattr(
        "backend.sources.x_reader._parse_twikit_tweets",
        lambda _client, entries: [item["entryId"] for item in entries],
    )
    gql = _ListGql()
    reader = TwikitXReader()
    client = _ListClient(gql)

    # The refresh poll only caches members; it starts the rotation clock.
    assert asyncio.run(reader._list_tweets(client, "list", 3)) == []
    status = reader.list_status()["list"]
    assert status["member_count"] == 2
    assert status["members_read_this_rotation"] == 0
    assert status["full_rotations_completed"] == 0
    assert status["current_rotation_started_at"] is not None

    assert asyncio.run(reader._list_tweets(client, "list", 3)) == ["tweet-a"]
    assert asyncio.run(reader._list_tweets(client, "list", 3)) == ["tweet-b"]
    status = reader.list_status()["list"]
    assert status["full_rotations_completed"] == 1
    assert status["members_read_this_rotation"] == 0
    assert status["oldest_member_age_seconds"] is not None

    assert asyncio.run(reader._list_tweets(client, "list", 3)) == ["tweet-a"]
    status = reader.list_status()["list"]
    assert status["members_read_this_rotation"] == 1
    assert status["full_rotations_completed"] == 1


def test_successful_list_timeline_reports_unverified_freshness(monkeypatch):
    fake_utils = ModuleType("twikit.utils")
    fake_utils.find_dict = lambda value, key, _find_one=True: [value[key]] if key in value else []
    monkeypatch.setitem(sys.modules, "twikit.utils", fake_utils)
    monkeypatch.setattr(
        "backend.sources.x_reader._parse_twikit_tweets",
        lambda _client, entries: [item["entryId"] for item in entries],
    )

    class SuccessfulGql:
        async def list_latest_tweets_timeline(self, *_args):
            return {"entries": [{"entryId": "tweet-a"}]}, None

    reader = TwikitXReader()
    assert asyncio.run(reader._list_tweets(_ListClient(SuccessfulGql()), "list", 3)) == ["tweet-a"]
    status = reader.list_status()["list"]
    assert status["freshness_mode"] == "timeline_unverified"
    assert status["timeline_reads"] == 1
    assert status["timeline_items_last_read"] == 1


def test_list_rotation_does_not_count_failed_member_read(monkeypatch):
    fake_utils = ModuleType("twikit.utils")
    fake_utils.find_dict = lambda value, key, _find_one=True: [value[key]] if key in value else []
    monkeypatch.setitem(sys.modules, "twikit.utils", fake_utils)
    reader = TwikitXReader()
    client = _ListClient(_ListGql())

    assert asyncio.run(reader._list_tweets(client, "list", 3)) == []

    async def fail(_client, user_id, _count):
        raise RuntimeError(f"read failed for {user_id}")

    monkeypatch.setattr(reader, "_user_tweets_by_id", fail)
    with pytest.raises(RuntimeError, match="read failed"):
        asyncio.run(reader._list_tweets(client, "list", 3))
    status = reader.list_status()["list"]
    assert status["members_read_this_rotation"] == 0
    assert status["full_rotations_completed"] == 0
    assert status["oldest_member_age_seconds"] == 0


def test_list_rotation_freshness_includes_unread_members(monkeypatch):
    reader = TwikitXReader()
    reader._list_member_cache["list"] = ["a", "b"]
    reader._list_rotation_started_at["list"] = 100.0
    reader._list_last_read_at["list"] = {"a": 109.0}
    monkeypatch.setattr("backend.sources.x_reader.time.monotonic", lambda: 120.0)

    status = reader.list_status()["list"]

    assert status["oldest_member_age_seconds"] == 20


def test_tweet_id_is_deduplicated_across_x_sources(tmp_path):
    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    for source_id in ("x-one", "x-two"):
        connection.execute(
            """INSERT INTO sources
               (id, name, type, homepage, feed_url, language, country, tier, enabled)
               VALUES (?, ?, 'twitter', 'https://x.com', 'https://x.com', 'en', 'GLOBAL', 'SPECIALIST_MEDIA', 1)""",
            (source_id, source_id),
        )
    raw = RawContent(
        "x-one", "X One", "twitter", "123", "https://x.com/a/status/123",
        "https://x.com/a/status/123", "title", "body", "@a", "en", None,
        "now", "now", metadata={"tweet_id": "123"},
    )
    duplicate = RawContent(
        "x-two", "X Two", "twitter", "123", "https://x.com/b/status/123",
        "https://x.com/b/status/123", "other title", "other body", "@b", "en", None,
        "now", "now", metadata={"tweet_id": "123"},
    )

    assert _insert_content(connection, raw) is not None
    assert _insert_content(connection, duplicate) is None
    assert connection.execute("SELECT COUNT(*) FROM contents").fetchone()[0] == 1
    connection.close()
