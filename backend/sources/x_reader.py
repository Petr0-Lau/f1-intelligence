from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import stat
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Protocol
from types import MethodType

from backend.sources.agent_reach import fetch as fetch_agent_reach
from backend.sources.base import RawContent, SourceConfig, iso
from backend.sources.normalize import canonicalize_url, clean_text


logger = logging.getLogger(__name__)
X_TYPES = {"twitter", "social", "x"}


class XReaderError(RuntimeError):
    def __init__(self, code: str, message: str = "") -> None:
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}".rstrip(": "))


class XReader(Protocol):
    def fetch(self, source: SourceConfig) -> list[RawContent]:
        ...

    def health_check(self, source: SourceConfig) -> bool:
        ...


def _int_env(name: str, default: int, maximum: int, minimum: int = 0) -> int:
    try:
        return max(minimum, min(int(os.environ.get(name, str(default))), maximum))
    except ValueError:
        return default


def _float_env(name: str, default: float, maximum: float, minimum: float = 0.0) -> float:
    try:
        return max(minimum, min(float(os.environ.get(name, str(default))), maximum))
    except ValueError:
        return default


def _error_code(exc: Exception) -> str:
    name = exc.__class__.__name__.casefold()
    message = str(exc)
    if "ratelimit" in name or "too many" in name or "429" in message:
        return "rate_limit"
    if "notfound" in name or "404" in message:
        return "not_found"
    if "unauthor" in name or "auth" in name or "login" in name:
        return "unauthorized"
    if "timeout" in name:
        return "timeout"
    if "unavailable" in name:
        return "not_found"
    if "connect" in name or "network" in name or isinstance(exc, OSError):
        return "network_error"
    if isinstance(exc, (KeyError, TypeError, IndexError, ValueError)):
        return "parse_error"
    return "graphql_error"


def _run(coroutine: Any) -> Any:
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coroutine)
    raise XReaderError("async_context", "X reader must run in the ingestion worker")


def _cookie_file() -> Path | None:
    value = os.environ.get("X_COOKIES_PATH", "").strip()
    if not value:
        return None
    path = Path(value).expanduser()
    if not path.is_file():
        raise XReaderError("session_missing", "X_COOKIES_PATH does not point to a file")
    if stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise XReaderError("insecure_session", "X_COOKIES_PATH must be mode 600")
    return path


def _agent_reach_credentials() -> dict[str, str]:
    credentials = {
        "auth_token": os.environ.get("X_AUTH_TOKEN", "").strip()
        or os.environ.get("TWITTER_AUTH_TOKEN", "").strip(),
        "ct0": os.environ.get("X_CT0", "").strip()
        or os.environ.get("TWITTER_CT0", "").strip(),
    }
    if all(credentials.values()):
        return credentials
    project_root = Path(__file__).resolve().parents[2]
    original_path = list(sys.path)
    try:
        # The checkout keeps a legacy root-level agent_reach.py wrapper, which
        # can shadow the installed Agent-Reach package when the service starts.
        sys.path[:] = [item for item in sys.path if Path(item or ".").resolve() != project_root]
        from agent_reach.config import Config

        config = Config(read_only=True)
        credentials["auth_token"] = credentials["auth_token"] or str(config.get("twitter_auth_token") or "")
        credentials["ct0"] = credentials["ct0"] or str(config.get("twitter_ct0") or "")
    except Exception:
        pass
    finally:
        sys.path[:] = original_path
    return credentials


def _load_cookies() -> dict[str, str]:
    path = _cookie_file()
    if path:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise XReaderError("invalid_session", "X cookie file is unreadable") from exc
        if isinstance(payload, list):
            payload = {item.get("name"): item.get("value") for item in payload if isinstance(item, dict)}
        if not isinstance(payload, dict):
            raise XReaderError("invalid_session", "X cookie file must contain a JSON object")
        cookies = {str(key): str(value) for key, value in payload.items() if value}
    else:
        cookies = _agent_reach_credentials()
    if not cookies.get("auth_token") or not cookies.get("ct0"):
        raise XReaderError("session_missing", "X auth_token and ct0 are not configured")
    return {"auth_token": cookies["auth_token"], "ct0": cookies["ct0"]}


async def _get_transaction_indices(transaction: Any, home_page: Any, session: Any, headers: dict[str, str]) -> tuple[int, list[int]]:
    """Find Twikit's transaction script in both old and current X bundles."""
    from twikit.x_client_transaction.transaction import INDICES_REGEX, ON_DEMAND_FILE_REGEX

    response = transaction.validate_response(home_page) or transaction.home_page_response
    html = str(response)
    on_demand_file = ON_DEMAND_FILE_REGEX.search(html)
    if on_demand_file:
        script_url = f"https://abs.twimg.com/responsive-web/client-web/ondemand.s.{on_demand_file.group(1)}a.js"
    else:
        # Current X HTML maps a numeric Webpack chunk id to "ondemand.s" and
        # repeats that id with the chunk hash later in the same bundle map.
        chunk = re.search(r"(\d+):[\"']ondemand\.s[\"']", html)
        script_url = None
        if chunk:
            chunk_id = chunk.group(1)
            for pattern in (rf"{re.escape(chunk_id)}:[\"']([0-9a-f]{{16,}})[\"']",):
                match = re.search(pattern, html[chunk.end():])
                if match:
                    script_url = f"https://abs.twimg.com/responsive-web/client-web/ondemand.s.{match.group(1)}a.js"
                    break
    if not script_url:
        raise Exception("Couldn't find X transaction script")

    script_response = await session.request(method="GET", url=script_url, headers=headers)
    indices = [match.group(2) for match in INDICES_REGEX.finditer(script_response.text)]
    if not indices:
        raise Exception("Couldn't get KEY_BYTE indices")
    return int(indices[0]), list(map(int, indices[1:]))


def _repair_twikit_user_data(value: Any) -> None:
    """Fill optional user fields required by Twikit's older model class."""
    if isinstance(value, dict):
        legacy = value.get("legacy")
        if isinstance(legacy, dict):
            entities = legacy.setdefault("entities", {})
            if not isinstance(entities, dict):
                entities = legacy["entities"] = {}
            description = entities.setdefault("description", {})
            if not isinstance(description, dict):
                description = entities["description"] = {}
            description.setdefault("urls", [])
            legacy.setdefault("pinned_tweet_ids_str", [])
            legacy.setdefault("withheld_in_countries", [])
        for child in value.values():
            _repair_twikit_user_data(child)
    elif isinstance(value, list):
        for child in value:
            _repair_twikit_user_data(child)


def _parse_twikit_tweets(client: Any, items: list[dict[str, Any]]) -> list[Any]:
    from twikit.tweet import tweet_from_data

    results = []
    for item in items:
        entry_id = str(item.get("entryId") or "")
        if not entry_id.startswith(("tweet", "profile-conversation", "profile-grid")):
            continue
        if entry_id.startswith("profile-conversation"):
            conversation_items = item.get("content", {}).get("items", [])
            if not conversation_items:
                continue
            item = conversation_items[0]
        _repair_twikit_user_data(item)
        tweet = tweet_from_data(client, item)
        if tweet is not None:
            results.append(tweet)
    return results


def _parse_created_at(value: Any) -> str | None:
    if not value:
        return None
    try:
        parsed = datetime.strptime(str(value), "%a %b %d %H:%M:%S %z %Y")
    except ValueError:
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat()


def _ref(tweet: Any) -> dict[str, Any] | None:
    if tweet is None:
        return None
    return {
        "tweet_id": clean_text(str(getattr(tweet, "id", ""))) or None,
        "author_handle": clean_text(str(getattr(getattr(tweet, "user", None), "screen_name", "") or "")) or None,
    }


def _media(tweet: Any) -> list[dict[str, Any]]:
    result = []
    for item in getattr(tweet, "media", []) or []:
        result.append(
            {
                "type": clean_text(str(getattr(item, "type", "") or "")) or None,
                "url": clean_text(str(getattr(item, "media_url", "") or getattr(item, "media_url_https", "") or "")) or None,
                "preview_url": clean_text(str(getattr(item, "media_url_https", "") or "")) or None,
            }
        )
    return result


def normalize_tweet(tweet: Any, source: SourceConfig, provider: str) -> RawContent:
    tweet_id = clean_text(str(getattr(tweet, "id", "")))
    user = getattr(tweet, "user", None)
    handle = clean_text(str(getattr(user, "screen_name", "") or source.metadata.get("handle") or ""))
    name = clean_text(str(getattr(user, "name", "") or "")) or None
    text = clean_text(str(getattr(tweet, "full_text", "") or getattr(tweet, "text", "") or ""))
    if not tweet_id or not text:
        raise XReaderError("parse_error", "tweet id or text is missing")
    url = f"https://x.com/{handle}/status/{tweet_id}" if handle else f"https://x.com/i/web/status/{tweet_id}"
    metrics = {
        "like_count": getattr(tweet, "favorite_count", None),
        "retweet_count": getattr(tweet, "retweet_count", None),
        "reply_count": getattr(tweet, "reply_count", None),
        "quote_count": getattr(tweet, "quote_count", None),
        "view_count": getattr(tweet, "view_count", None),
    }
    raw_data = getattr(tweet, "_data", None)
    media = _media(tweet)
    metadata = {
        "platform": "x",
        "provider": provider,
        "tweet_id": tweet_id,
        "author_id": clean_text(str(getattr(user, "id", "") or "")) or None,
        "author_handle": handle or None,
        "author_name": name,
        "reply_to": getattr(tweet, "in_reply_to", None),
        "quoted_tweet": _ref(getattr(tweet, "quote", None)),
        "retweeted_tweet": _ref(getattr(tweet, "retweeted_tweet", None)),
        "media": media,
        "images": [item["url"] for item in media if item["type"] in {"photo", "image"} and item["url"]],
        "videos": [item["url"] for item in media if item["type"] in {"video", "animated_gif"} and item["url"]],
        "urls": getattr(tweet, "urls", []) or [],
        "metrics": metrics,
        "raw_source": raw_data if isinstance(raw_data, dict) else provider,
    }
    fetched_at = iso()
    return RawContent(
        source_id=source.id,
        source_name=source.name,
        source_type=source.type,
        external_id=tweet_id,
        url=url,
        canonical_url=canonicalize_url(url),
        title=f"@{handle}: {text[:120]}" if handle else text[:120],
        content=text,
        author=f"@{handle}" if handle else None,
        language=clean_text(str(getattr(tweet, "lang", "") or source.language)) or source.language,
        published_at=_parse_created_at(getattr(tweet, "created_at", None)),
        discovered_at=fetched_at,
        fetched_at=fetched_at,
        metadata=metadata,
        fulltext=text,
        fulltext_status="AVAILABLE",
    )


class TwikitXReader:
    provider = "twikit"

    def __init__(self) -> None:
        self._user_ids: dict[str, str] = {}
        self._list_member_cache: dict[str, list[str]] = {}
        self._list_member_offsets: dict[str, int] = {}
        self._list_member_refreshed_at: dict[str, float] = {}
        self._list_timeline_unavailable: set[str] = set()
        self._list_last_read_at: dict[str, dict[str, float]] = {}
        self._list_rotation_started_at: dict[str, float] = {}
        self._list_reads_this_rotation: dict[str, int] = {}
        self._list_rotations_completed: dict[str, int] = {}
        self._list_timeline_last_success_at: dict[str, float] = {}
        self._list_timeline_reads: dict[str, int] = {}
        self._list_timeline_items: dict[str, int] = {}

    def _client(self) -> Any:
        try:
            from twikit import Client
        except ImportError as exc:
            raise XReaderError("not_installed", "twikit is not installed") from exc
        kwargs: dict[str, Any] = {"timeout": _float_env("X_TIMEOUT_SECONDS", 30.0, 120.0, 5.0)}
        proxy = os.environ.get("X_PROXY", "").strip() or os.environ.get("TWITTER_PROXY", "").strip()
        if proxy:
            kwargs["proxy"] = proxy
        client = Client(language="en-US", **kwargs)
        transaction = getattr(client, "client_transaction", None)
        if transaction is not None:
            transaction.get_indices = MethodType(_get_transaction_indices, transaction)
        client.set_cookies(_load_cookies())
        return client

    async def _close(self, client: Any) -> None:
        http = getattr(client, "http", None)
        close = getattr(http, "aclose", None)
        if close:
            await close()

    async def _user_tweets(self, client: Any, handle: str, count: int) -> list[Any]:
        user_id = self._user_ids.get(handle.casefold())
        if not user_id:
            response, _ = await client.gql.user_by_screen_name(handle)
            result = response.get("data", {}).get("user", {}).get("result", {})
            if result.get("__typename") == "UserUnavailable":
                raise XReaderError("not_found", "X user is unavailable")
            user_id = clean_text(str(result.get("rest_id") or ""))
            if not user_id:
                raise XReaderError("not_found", "X user id is missing")
            self._user_ids[handle.casefold()] = user_id
        return await self._user_tweets_by_id(client, user_id, count)

    async def _user_tweets_by_id(self, client: Any, user_id: str, count: int) -> list[Any]:
        from twikit.utils import find_dict

        response, _ = await client.gql.user_tweets(user_id, count, None)
        groups = find_dict(response, "instructions", True)
        if not groups:
            return []
        instructions = groups[0]
        return _parse_twikit_tweets(client, instructions[-1].get("entries", []))

    @staticmethod
    def _list_member_ids(entries: list[dict[str, Any]]) -> list[str]:
        members: list[str] = []
        seen: set[str] = set()

        def visit(value: Any) -> None:
            if isinstance(value, dict):
                legacy = value.get("legacy")
                user_id = clean_text(str(value.get("rest_id") or ""))
                if user_id and isinstance(legacy, dict) and legacy.get("screen_name") and user_id not in seen:
                    seen.add(user_id)
                    members.append(user_id)
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        for entry in entries:
            if isinstance(entry, dict) and str(entry.get("entryId") or "").startswith("user"):
                visit(entry)
        return members

    async def _list_members(self, client: Any, list_id: str) -> tuple[list[str], bool]:
        cached = self._list_member_cache.get(list_id)
        refreshed_at = self._list_member_refreshed_at.get(list_id, 0.0)
        if cached and time.monotonic() - refreshed_at < 1800.0:
            return cached, False

        from twikit.utils import find_dict

        response, _ = await client.gql.list_members(list_id, 100, None)
        entry_groups = find_dict(response, "entries", True)
        entries = entry_groups[0] if entry_groups else []
        members = self._list_member_ids(entries)
        if not members:
            raise XReaderError("not_found", "X List has no readable members")
        self._list_member_cache[list_id] = members
        self._list_member_offsets[list_id] = self._list_member_offsets.get(list_id, 0) % len(members)
        self._list_member_refreshed_at[list_id] = time.monotonic()
        # A refreshed member set starts a fresh rotation pass for freshness
        # measurement, so the current pass never reports stale ages.
        self._list_last_read_at[list_id] = {}
        self._list_reads_this_rotation[list_id] = 0
        self._list_rotation_started_at[list_id] = time.monotonic()
        return members, True

    async def _list_member_tweets(self, client: Any, list_id: str, count: int) -> list[Any]:
        members, refreshed = await self._list_members(client, list_id)
        if refreshed:
            logger.info("[x-reader] refreshed List members; deferring timeline read to the next poll")
            return []
        offset = self._list_member_offsets.get(list_id, 0) % len(members)
        member = members[offset]
        self._list_member_offsets[list_id] = (offset + 1) % len(members)
        items = await self._user_tweets_by_id(client, member, count)
        # Only successful reads advance freshness; a failed request must remain
        # visible as stale instead of making the rotation look complete.
        now = time.monotonic()
        self._list_last_read_at.setdefault(list_id, {})[member] = now
        self._list_rotation_started_at.setdefault(list_id, now)
        reads = self._list_reads_this_rotation.get(list_id, 0) + 1
        if reads >= len(members):
            # One full pass over every member completed: full-list freshness is
            # bounded by this rotation's slowest member.
            self._list_rotations_completed[list_id] = self._list_rotations_completed.get(list_id, 0) + 1
            self._list_reads_this_rotation[list_id] = 0
            self._list_rotation_started_at[list_id] = now
        else:
            self._list_reads_this_rotation[list_id] = reads
        return items

    def list_status(self) -> dict[str, Any]:
        """Report conservative full-List freshness state (ISSUE-002).

        `oldest_member_age_seconds` is the age of the member that has been
        waiting the longest since its last poll, the conservative bound on
        how stale the slowest List member can be. A successful direct timeline
        read is reported separately because it does not prove member coverage.
        """
        now = time.monotonic()
        result: dict[str, Any] = {}
        list_ids = set(self._list_member_cache) | set(self._list_timeline_last_success_at)
        for list_id in list_ids:
            members = self._list_member_cache.get(list_id, [])
            timeline_at = self._list_timeline_last_success_at.get(list_id)
            if timeline_at is not None and not members:
                result[list_id] = {
                    "freshness_mode": "timeline_unverified",
                    "last_timeline_success_at": (
                        datetime.now(timezone.utc) - timedelta(seconds=now - timeline_at)
                    ).isoformat(),
                    "timeline_reads": self._list_timeline_reads.get(list_id, 0),
                    "timeline_items_last_read": self._list_timeline_items.get(list_id, 0),
                }
                continue
            read_at = self._list_last_read_at.get(list_id, {})
            started = self._list_rotation_started_at.get(list_id)
            ages = [now - ts for ts in read_at.values()]
            if started and len(read_at) < len(members):
                # Members not read in this rotation have been waiting since
                # it started; omitting them would under-report List staleness.
                ages.append(now - started)
            result[list_id] = {
                "member_count": len(members),
                "members_read_this_rotation": self._list_reads_this_rotation.get(list_id, 0),
                "full_rotations_completed": self._list_rotations_completed.get(list_id, 0),
                "current_rotation_started_at": (
                    datetime.now(timezone.utc) - timedelta(seconds=now - started)
                ).isoformat()
                if started
                else None,
                "oldest_member_age_seconds": round(max(ages)) if ages else None,
            }
        return result

    async def _list_tweets(self, client: Any, list_id: str, count: int) -> list[Any]:
        if list_id in self._list_timeline_unavailable:
            return await self._list_member_tweets(client, list_id, count)
        try:
            response, _ = await client.gql.list_latest_tweets_timeline(list_id, count, None)
        except Exception as exc:
            if _error_code(exc) != "not_found":
                raise
            self._list_timeline_unavailable.add(list_id)
            await self._list_members(client, list_id)
            logger.warning("[x-reader] ListLatestTweetsTimeline returned 404; using cached List members")
            return []
        from twikit.utils import find_dict

        items = find_dict(response, "entries", True)
        if not items:
            self._list_timeline_last_success_at[list_id] = time.monotonic()
            self._list_timeline_reads[list_id] = self._list_timeline_reads.get(list_id, 0) + 1
            self._list_timeline_items[list_id] = 0
            return []
        parsed = _parse_twikit_tweets(client, items[0])
        self._list_timeline_last_success_at[list_id] = time.monotonic()
        self._list_timeline_reads[list_id] = self._list_timeline_reads.get(list_id, 0) + 1
        self._list_timeline_items[list_id] = len(parsed)
        return parsed

    async def _read_with_client(self, client: Any, source: SourceConfig, count: int) -> list[Any]:
        list_id = clean_text(str(source.metadata.get("list_id") or ""))
        if list_id:
            return await self._list_tweets(client, list_id, count)
        handle = clean_text(str(source.metadata.get("handle") or "")).lstrip("@")
        if not handle:
            raise XReaderError("invalid_config", f"X source {source.id} has no handle or list_id")
        return await self._user_tweets(client, handle, count)

    def get_user_tweets(self, handle: str, count: int = 20) -> list[Any]:
        async def run() -> list[Any]:
            client = self._client()
            try:
                return await self._user_tweets(client, handle, count)
            finally:
                await self._close(client)

        return _run(run())

    def get_list_tweets(self, list_id: str, count: int = 20) -> list[Any]:
        async def run() -> list[Any]:
            client = self._client()
            try:
                return await self._list_tweets(client, list_id, count)
            finally:
                await self._close(client)

        return _run(run())

    def get_tweet(self, tweet_id: str) -> Any:
        async def run() -> Any:
            client = self._client()
            try:
                return await client.get_tweet_by_id(tweet_id)
            finally:
                await self._close(client)

        return _run(run())

    def search_tweets(self, query: str, count: int = 20) -> list[Any]:
        async def run() -> list[Any]:
            client = self._client()
            try:
                result = await client.search_tweet(query, "Latest", count=count)
                return list(result)
            finally:
                await self._close(client)

        return _run(run())

    def _read(self, source: SourceConfig, count: int) -> list[Any]:
        list_id = clean_text(str(source.metadata.get("list_id") or ""))
        if list_id:
            return self.get_list_tweets(list_id, count)
        handle = clean_text(str(source.metadata.get("handle") or "")).lstrip("@")
        if not handle:
            raise XReaderError("invalid_config", f"X source {source.id} has no handle or list_id")
        return self.get_user_tweets(handle, count)

    def fetch(self, source: SourceConfig) -> list[RawContent]:
        try:
            configured_count = int(source.metadata.get("max_results", 20))
        except (TypeError, ValueError):
            configured_count = 20
        count = _int_env("F1_X_MAX_RESULTS", configured_count, 50, 1)
        try:
            tweets = self._read(source, count)
            return [normalize_tweet(tweet, source, self.provider) for tweet in tweets]
        except XReaderError:
            raise
        except Exception as exc:
            raise XReaderError(_error_code(exc), "Twikit request failed") from exc

    def fetch_many(self, sources: list[SourceConfig]) -> dict[str, list[RawContent] | XReaderError]:
        async def run() -> dict[str, list[RawContent] | XReaderError]:
            results: dict[str, list[RawContent] | XReaderError] = {}
            try:
                client = self._client()
            except XReaderError as exc:
                return {source.id: exc for source in sources}
            try:
                for index, source in enumerate(sources):
                    try:
                        configured_count = int(source.metadata.get("max_results", 20))
                    except (TypeError, ValueError):
                        configured_count = 20
                    count = _int_env("F1_X_MAX_RESULTS", configured_count, 50, 1)
                    try:
                        tweets = await self._read_with_client(client, source, count)
                        results[source.id] = [normalize_tweet(tweet, source, self.provider) for tweet in tweets]
                    except XReaderError as exc:
                        results[source.id] = exc
                        if exc.code in {"rate_limit", "unauthorized", "session_missing", "insecure_session"}:
                            for remaining in sources[index + 1:]:
                                results[remaining.id] = XReaderError(
                                    "batch_aborted", "Twikit batch stopped after a provider failure"
                                )
                            break
                    except Exception as exc:
                        results[source.id] = XReaderError(_error_code(exc), "Twikit request failed")
            finally:
                await self._close(client)
            return results

        return _run(run())

    def health_check(self, source: SourceConfig) -> bool:
        try:
            self._read(source, 1)
            return True
        except XReaderError:
            return False
        except Exception:
            return False


class AgentReachXReader:
    provider = "agent-reach"

    def fetch(self, source: SourceConfig) -> list[RawContent]:
        handles = source.metadata.get("fallback_handles") or []
        if not handles:
            return fetch_agent_reach(source)
        results: list[RawContent] = []
        seen: set[str] = set()
        for handle in handles:
            fallback_source = SourceConfig(
                **{
                    **source.__dict__,
                    "metadata": {
                        **source.metadata,
                        "handle": handle,
                        "fallback_handles": [],
                    },
                }
            )
            for item in fetch_agent_reach(fallback_source):
                if item.external_id and item.external_id in seen:
                    continue
                if item.external_id:
                    seen.add(item.external_id)
                results.append(item)
        return results

    def health_check(self, source: SourceConfig) -> bool:
        try:
            self.fetch(source)
            return True
        except Exception:
            return False


class XReaderRouter:
    def __init__(self, primary: XReader | None = None, fallback: XReader | None = None) -> None:
        self.primary = primary or TwikitXReader()
        self.fallback = fallback or AgentReachXReader()
        self._consecutive_failures = 0
        self._unhealthy_until = 0.0
        self._fallback_unhealthy_until = 0.0
        self._active_provider = "twikit"
        self._primary_health = "unknown"
        self._fallback_health = "unknown"
        self._last_success_at: str | None = None
        self._last_poll_at: str | None = None
        self._poll_latency_ms: int | None = None
        self._tweets_received = 0
        self._new_tweets = 0
        self._duplicate_tweets = 0
        self._fallback_count = 0

    def _cooldown(self) -> float:
        return _float_env("X_PRIMARY_COOLDOWN_SECONDS", 300.0, 86400.0, 1.0)

    def _threshold(self) -> int:
        return _int_env("X_PRIMARY_FAILURE_THRESHOLD", 3, 20, 1)

    def _retries(self) -> int:
        return _int_env("X_PRIMARY_RETRIES", 1, 2, 0)

    def _retry_delay(self, attempt: int) -> float:
        base = _float_env("X_RETRY_BASE_SECONDS", 0.5, 10.0, 0.0)
        return min(10.0, base * (2**attempt) + random.uniform(0, base / 2 if base else 0))

    def _mark_primary_success(self) -> None:
        recovered = self._primary_health == "unhealthy"
        self._consecutive_failures = 0
        self._unhealthy_until = 0.0
        self._fallback_unhealthy_until = 0.0
        self._active_provider = "twikit"
        self._primary_health = "healthy"
        if recovered:
            logger.info("[x-reader] twikit health restored, switching primary back")

    def _mark_primary_failure(self, error: XReaderError) -> None:
        self._consecutive_failures += 1
        self._primary_health = "unhealthy" if self._consecutive_failures >= self._threshold() else "degraded"
        logger.warning(
            "[x-reader] provider=twikit error=%s consecutive_failures=%s",
            error.code,
            self._consecutive_failures,
        )
        if self._consecutive_failures >= self._threshold() and self._unhealthy_until <= time.monotonic():
            self._unhealthy_until = time.monotonic() + self._cooldown()
            self._active_provider = "agent-reach"
            self._fallback_count += 1
            logger.warning("[x-reader] primary unhealthy, switching to agent-reach")

    def _record_success(self, provider: str, count: int, latency_ms: int) -> None:
        now = iso()
        self._active_provider = provider
        self._last_success_at = now
        self._last_poll_at = now
        self._poll_latency_ms = latency_ms
        self._tweets_received += count
        if provider == "agent-reach":
            self._fallback_health = "healthy"
        logger.info(
            "[x-reader] provider=%s status=ok tweets=%s latency=%sms",
            provider,
            count,
            latency_ms,
        )

    def _fetch_fallback(self, source: SourceConfig, started: float) -> list[RawContent]:
        if self._fallback_unhealthy_until > time.monotonic():
            raise XReaderError("fallback_unavailable", "Agent-Reach is cooling down after a failed request")
        try:
            items = self.fallback.fetch(source)
            self._record_success("agent-reach", len(items), int((time.monotonic() - started) * 1000))
            return items
        except Exception as exc:
            self._fallback_health = "unhealthy"
            self._fallback_unhealthy_until = time.monotonic() + self._cooldown()
            raise XReaderError("fallback_failed", "Agent-Reach request failed") from exc

    def fetch(self, source: SourceConfig) -> list[RawContent]:
        started = time.monotonic()
        self._last_poll_at = iso()
        if self._unhealthy_until > time.monotonic():
            return self._fetch_fallback(source, started)

        if self._unhealthy_until and not self.primary.health_check(source):
            self._mark_primary_failure(XReaderError("health_check_failed"))
            return self._fetch_fallback(source, started)

        last_error: XReaderError | None = None
        for attempt in range(self._retries() + 1):
            try:
                items = self.primary.fetch(source)
                self._mark_primary_success()
                self._record_success("twikit", len(items), int((time.monotonic() - started) * 1000))
                return items
            except XReaderError as exc:
                last_error = exc
                if attempt < self._retries():
                    time.sleep(self._retry_delay(attempt))
        self._mark_primary_failure(last_error or XReaderError("primary_failed"))
        if self._unhealthy_until <= time.monotonic():
            raise last_error or XReaderError("primary_failed")
        return self._fetch_fallback(source, started)

    def fetch_many(self, sources: list[SourceConfig]) -> dict[str, list[RawContent] | XReaderError]:
        if not sources:
            return {}
        if not hasattr(self.primary, "fetch_many"):
            results: dict[str, list[RawContent] | XReaderError] = {}
            for source in sources:
                try:
                    results[source.id] = self.fetch(source)
                except XReaderError as exc:
                    results[source.id] = exc
            return results

        started = time.monotonic()
        if self._unhealthy_until > time.monotonic():
            results = {}
            for source in sources:
                try:
                    results[source.id] = self._fetch_fallback(source, started)
                except XReaderError as exc:
                    results[source.id] = exc
            return results

        try:
            raw_results = self.primary.fetch_many(sources)
        except XReaderError as exc:
            raw_results = {source.id: exc for source in sources}
        except Exception as exc:
            raw_results = {
                source.id: XReaderError(_error_code(exc), "Twikit batch request failed")
                for source in sources
            }
        results: dict[str, list[RawContent] | XReaderError] = {}
        for source in sources:
            value = raw_results.get(source.id)
            if isinstance(value, XReaderError):
                if value.code != "batch_aborted":
                    if value.code == "rate_limit":
                        self._consecutive_failures = max(0, self._threshold() - 1)
                    self._mark_primary_failure(value)
                if self._unhealthy_until > time.monotonic():
                    try:
                        results[source.id] = self._fetch_fallback(source, started)
                    except XReaderError as exc:
                        results[source.id] = exc
                else:
                    results[source.id] = value
                continue
            items = value or []
            self._mark_primary_success()
            self._record_success("twikit", len(items), int((time.monotonic() - started) * 1000))
            results[source.id] = items
        return results

    def record_ingest(self, new_tweets: int = 0, duplicate_tweets: int = 0) -> None:
        self._new_tweets += new_tweets
        self._duplicate_tweets += duplicate_tweets

    def active_provider(self) -> str:
        return self._active_provider

    def status(self) -> dict[str, Any]:
        remaining = self._unhealthy_until - time.monotonic()
        return {
            "active_provider": self._active_provider,
            "primary_health": self._primary_health,
            "fallback_health": self._fallback_health,
            "last_success_at": self._last_success_at,
            "last_poll_at": self._last_poll_at,
            "poll_latency_ms": self._poll_latency_ms,
            "tweets_received": self._tweets_received,
            "new_tweets": self._new_tweets,
            "duplicate_tweets": self._duplicate_tweets,
            "consecutive_failures": self._consecutive_failures,
            "fallback_count": self._fallback_count,
            "cooldown_until": (datetime.now(timezone.utc) + timedelta(seconds=remaining)).isoformat()
            if remaining > 0
            else None,
            "list_freshness": (
                self.primary.list_status()
                if hasattr(self.primary, "list_status")
                else {}
            ),
        }


_ROUTER = XReaderRouter()


def fetch(source: SourceConfig) -> list[RawContent]:
    return _ROUTER.fetch(source)


def fetch_many(sources: list[SourceConfig]) -> dict[str, list[RawContent] | XReaderError]:
    return _ROUTER.fetch_many(sources)


def record_ingest(new_tweets: int = 0, duplicate_tweets: int = 0) -> None:
    _ROUTER.record_ingest(new_tweets, duplicate_tweets)


def status() -> dict[str, Any]:
    return _ROUTER.status()


def active_provider() -> str:
    return _ROUTER.active_provider()
