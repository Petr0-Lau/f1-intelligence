from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Optional

from backend.sources.base import RawContent, SourceConfig, iso
from backend.sources.normalize import canonicalize_url, clean_text


class AgentReachError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _command() -> list[str]:
    return shlex.split(os.environ.get("F1_TWITTER_COMMAND", "twitter"))


def _child_env() -> dict[str, str]:
    env = os.environ.copy()
    project_root = Path(__file__).resolve().parents[2]
    original_path = list(sys.path)
    try:
        # Avoid the checkout's legacy root-level agent_reach.py shadowing the
        # installed Agent-Reach package when resolving its read-only config.
        sys.path[:] = [item for item in sys.path if Path(item or ".").resolve() != project_root]
        from agent_reach.config import Config

        config = Config(read_only=True)
        for env_name, config_key in (
            ("TWITTER_AUTH_TOKEN", "twitter_auth_token"),
            ("TWITTER_CT0", "twitter_ct0"),
        ):
            if not env.get(env_name):
                value = config.get(config_key)
                if value:
                    env[env_name] = str(value)
    except Exception:
        # Agent-Reach is optional; the normal env-only path remains usable.
        pass
    finally:
        sys.path[:] = original_path
    return env


def _published_at(tweet: dict[str, Any]) -> Optional[str]:
    for key in ("createdAtISO", "createdAt"):
        value = tweet.get(key)
        if not value:
            continue
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            try:
                parsed = parsedate_to_datetime(str(value))
            except (TypeError, ValueError, IndexError):
                continue
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc).isoformat()
    return None


def _error_from_payload(payload: object) -> Optional[AgentReachError]:
    if not isinstance(payload, dict) or payload.get("ok") is not False:
        return None
    error = payload.get("error")
    if not isinstance(error, dict):
        return AgentReachError("api_error", "twitter command returned an error")
    return AgentReachError(
        str(error.get("code") or "api_error"),
        clean_text(str(error.get("message") or "twitter command failed"))[:240],
    )


def _tweets(stdout: str) -> list[dict[str, Any]]:
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise AgentReachError("invalid_output", "twitter command returned invalid JSON") from exc
    error = _error_from_payload(payload)
    if error:
        raise error
    data = payload.get("data") if isinstance(payload, dict) else payload
    if not isinstance(data, list):
        raise AgentReachError("invalid_output", "twitter command returned no tweet list")
    return [item for item in data if isinstance(item, dict)]


def fetch(source: SourceConfig) -> list[RawContent]:
    handle = str(source.metadata.get("handle") or "").lstrip("@").strip()
    if not handle:
        raise AgentReachError("invalid_config", f"X source {source.id} has no handle")
    try:
        max_results = max(1, min(int(source.metadata.get("max_results", 20)), 50))
    except (TypeError, ValueError):
        max_results = 20
    command = [*_command(), "user-posts", handle, "--max", str(max_results), "--json"]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=max(5, min(int(os.environ.get("F1_X_TIMEOUT_SECONDS", "30")), 120)),
            env=_child_env(),
            check=False,
        )
    except FileNotFoundError as exc:
        raise AgentReachError("not_installed", "twitter CLI is not installed") from exc
    except subprocess.TimeoutExpired as exc:
        raise AgentReachError("timeout", "twitter command timed out") from exc

    if completed.returncode != 0 and not completed.stdout:
        raise AgentReachError("command_failed", "twitter command exited unsuccessfully")
    tweets = _tweets(completed.stdout)
    if completed.returncode != 0:
        raise AgentReachError("command_failed", "twitter command exited unsuccessfully")

    fetched_at = iso()
    results: list[RawContent] = []
    for tweet in tweets:
        tweet_id = clean_text(str(tweet.get("id") or ""))
        text = clean_text(str(tweet.get("text") or tweet.get("articleText") or ""))
        author = tweet.get("author") if isinstance(tweet.get("author"), dict) else {}
        screen_name = clean_text(str(author.get("screenName") or handle))
        if not tweet_id or not text:
            continue
        url = f"https://x.com/{screen_name}/status/{tweet_id}"
        metrics = tweet.get("metrics") if isinstance(tweet.get("metrics"), dict) else {}
        media = tweet.get("media") if isinstance(tweet.get("media"), list) else []
        images = tweet.get("images") if isinstance(tweet.get("images"), list) else []
        videos = tweet.get("videos") if isinstance(tweet.get("videos"), list) else []
        results.append(
            RawContent(
                source_id=source.id,
                source_name=source.name,
                source_type=source.type,
                external_id=tweet_id,
                url=url,
                canonical_url=canonicalize_url(url),
                title=f"@{screen_name}: {text[:120]}",
                content=text,
                author=f"@{screen_name}",
                language=clean_text(str(tweet.get("lang") or source.language)) or source.language,
                published_at=_published_at(tweet),
                discovered_at=fetched_at,
                fetched_at=fetched_at,
                metadata={
                    "platform": "x",
                    "provider": "agent-reach",
                    "handle": screen_name,
                    "tweet_id": tweet_id,
                    "author_id": clean_text(str(author.get("id") or author.get("idStr") or "")) or None,
                    "author_handle": screen_name,
                    "author_name": clean_text(str(author.get("name") or "")) or None,
                    "reply_to": tweet.get("replyTo") or tweet.get("reply_to"),
                    "quoted_tweet": tweet.get("quotedTweet") or tweet.get("quoted_tweet"),
                    "retweeted_tweet": tweet.get("retweetedTweet") or tweet.get("retweeted_tweet"),
                    "media": media,
                    "images": images,
                    "videos": videos,
                    "metrics": metrics,
                    "urls": tweet.get("urls") if isinstance(tweet.get("urls"), list) else [],
                    "is_retweet": bool(tweet.get("isRetweet", False)),
                    "raw_source": tweet,
                },
                fulltext=text,
                fulltext_status="AVAILABLE",
            )
        )
    return results
