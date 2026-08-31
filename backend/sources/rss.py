from __future__ import annotations

import calendar
import json
import urllib.request
from datetime import datetime, timezone
from typing import Optional

import feedparser

from backend.sources.base import RawContent, SourceConfig, iso
from backend.sources.normalize import canonicalize_url, clean_text


USER_AGENT = "F1-Intelligence/0.1 (+local research)"
MAX_FEED_BYTES = 4 * 1024 * 1024


def _entry_date(entry: object) -> Optional[str]:
    for field in ("published_parsed", "updated_parsed", "created_parsed"):
        value = getattr(entry, field, None)
        if value:
            return datetime.fromtimestamp(calendar.timegm(value), tz=timezone.utc).isoformat()
    return None


def _entry_content(entry: object) -> str:
    content = getattr(entry, "content", None)
    if content and isinstance(content, list):
        return clean_text(content[0].get("value", ""))
    return clean_text(getattr(entry, "summary", "") or getattr(entry, "description", ""))


def _read_feed(url: str, accept: str) -> tuple[bytes, int | None, str | None]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urllib.request.urlopen(request, timeout=20) as response:
        body = response.read(MAX_FEED_BYTES + 1)
        status = getattr(response, "status", None)
        content_type = response.headers.get("Content-Type") if response.headers else None
    return body, status, content_type


def _empty_feed_error(status: int | None, content_type: str | None, size: int) -> ValueError:
    details = [f"bytes={size}"]
    if status is not None:
        details.insert(0, f"status={status}")
    if content_type:
        details.insert(1, f"content_type={content_type.split(';', 1)[0]}")
    return ValueError("feed parsed successfully but contained no entries (" + ", ".join(details) + ")")


def _fetch_json(source: SourceConfig, url: str) -> list[RawContent]:
    body, _status, _content_type = _read_feed(url, "application/json")
    if len(body) > MAX_FEED_BYTES:
        raise ValueError(f"JSON feed exceeds {MAX_FEED_BYTES} bytes")
    try:
        payload = json.loads(body)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("configured JSON feed returned invalid JSON") from exc
    articles = payload.get("articles") if isinstance(payload, dict) else None
    if not isinstance(articles, list):
        raise ValueError("configured JSON feed contained no articles")
    fetched_at = iso()
    results: list[RawContent] = []
    for article in articles:
        if not isinstance(article, dict):
            continue
        links = article.get("links") or {}
        web_link = links.get("web") if isinstance(links, dict) else None
        url_value = web_link.get("href") if isinstance(web_link, dict) else None
        url_value = clean_text(url_value if isinstance(url_value, str) else "")
        title = clean_text(article.get("headline") if isinstance(article.get("headline"), str) else "")
        if not url_value or not title:
            continue
        canonical = canonicalize_url(url_value)
        external_id = article.get("id")
        results.append(
            RawContent(
                source_id=source.id,
                source_name=source.name,
                source_type=source.type,
                external_id=clean_text(str(external_id)) if external_id is not None else None,
                url=url_value,
                canonical_url=canonical,
                title=title,
                content=clean_text(article.get("description") if isinstance(article.get("description"), str) else ""),
                author=clean_text(article.get("byline") if isinstance(article.get("byline"), str) else "") or None,
                language=source.language,
                published_at=clean_text(article.get("published") if isinstance(article.get("published"), str) else "") or None,
                discovered_at=fetched_at,
                fetched_at=fetched_at,
                metadata={"feed_url": source.feed_url, "transport_url": url, "format": "json"},
            )
        )
    if not results:
        raise ValueError("configured JSON feed contained no usable articles")
    return results


def fetch(source: SourceConfig) -> list[RawContent]:
    body, status, content_type = _read_feed(source.feed_url, "application/rss+xml, application/atom+xml, application/xml, text/xml")
    if len(body) > MAX_FEED_BYTES:
        raise ValueError(f"feed exceeds {MAX_FEED_BYTES} bytes")
    parsed = feedparser.parse(body)
    if not parsed.entries:
        json_feed_url = source.metadata.get("json_feed_url")
        if isinstance(json_feed_url, str) and json_feed_url:
            return _fetch_json(source, json_feed_url)
        raise _empty_feed_error(status, content_type, len(body))
    fetched_at = iso()
    results: list[RawContent] = []
    for entry in parsed.entries:
        url = clean_text(getattr(entry, "link", ""))
        title = clean_text(getattr(entry, "title", ""))
        if not url or not title:
            continue
        canonical = canonicalize_url(url)
        results.append(
            RawContent(
                source_id=source.id,
                source_name=source.name,
                source_type=source.type,
                external_id=clean_text(getattr(entry, "id", "")) or None,
                url=url,
                canonical_url=canonical,
                title=title,
                content=_entry_content(entry),
                author=clean_text(getattr(entry, "author", "")) or None,
                language=source.language,
                published_at=_entry_date(entry),
                discovered_at=fetched_at,
                fetched_at=fetched_at,
                metadata={"feed_url": source.feed_url},
            )
        )
    return results
