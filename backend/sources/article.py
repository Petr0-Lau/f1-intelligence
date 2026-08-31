from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
import urllib.error
import urllib.request
from typing import Optional

from backend.sources.base import iso
from backend.sources.normalize import clean_text, canonicalize_url


MAX_ARTICLE_BYTES = 6 * 1024 * 1024
ARTICLE_TIMEOUT_SECONDS = 20
ARTICLE_USER_AGENT = "Mozilla/5.0 (compatible; F1-Intelligence/0.1; +https://f1-intelligence.local)"


@dataclass(frozen=True)
class FullTextResult:
    text: str
    status: str
    fetched_at: str
    error: Optional[str] = None


class _ArticleParser(HTMLParser):
    _block_tags = {"p", "h1", "h2", "h3", "blockquote", "li"}
    _container_tags = {"article", "main"}
    _ignored_tags = {"aside", "footer", "form", "header", "nav", "noscript", "script", "style", "svg"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._container_depth = 0
        self._ignored_depth = 0
        self._current_tag: Optional[str] = None
        self._buffer: list[str] = []
        self._all_blocks: list[str] = []
        self._article_blocks: list[str] = []

    def handle_starttag(self, tag: str, _attrs: list[tuple[str, Optional[str]]]) -> None:
        tag = tag.casefold()
        if tag in self._ignored_tags:
            self._ignored_depth += 1
        if tag in self._container_tags:
            self._container_depth += 1
        if tag in self._block_tags and self._ignored_depth == 0:
            self._current_tag = tag
            self._buffer = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.casefold()
        if tag in self._block_tags and self._current_tag == tag:
            value = clean_text(" ".join(self._buffer))
            if value:
                self._all_blocks.append(value)
                if self._container_depth:
                    self._article_blocks.append(value)
            self._current_tag = None
            self._buffer = []
        if tag in self._container_tags and self._container_depth:
            self._container_depth -= 1
        if tag in self._ignored_tags and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._current_tag and self._ignored_depth == 0:
            self._buffer.append(data)

    def text(self) -> str:
        blocks = self._article_blocks or self._all_blocks
        unique: list[str] = []
        for block in blocks:
            if not unique or block != unique[-1]:
                unique.append(block)
        return "\n\n".join(unique)


def _result(text: str, status: str, error: Optional[str] = None) -> FullTextResult:
    return FullTextResult(text=text, status=status, fetched_at=iso(), error=error)


def fetch_fulltext(url: str) -> FullTextResult:
    try:
        target = canonicalize_url(url)
        request = urllib.request.Request(
            target,
            headers={
                "Accept": "text/html,application/xhtml+xml",
                "User-Agent": ARTICLE_USER_AGENT,
            },
        )
        with urllib.request.urlopen(request, timeout=ARTICLE_TIMEOUT_SECONDS) as response:
            content_type = response.headers.get_content_type()
            if content_type not in {"text/html", "application/xhtml+xml"}:
                return _result("", "FAILED", f"unexpected content type: {content_type}")
            body = response.read(MAX_ARTICLE_BYTES + 1)
        if len(body) > MAX_ARTICLE_BYTES:
            return _result("", "FAILED", "article exceeds response-size limit")
        parser = _ArticleParser()
        charset = response.headers.get_content_charset() or "utf-8"
        parser.feed(body.decode(charset, errors="replace"))
        text = parser.text()
        if len(text) < 240 or len(text.splitlines()) < 2:
            return _result("", "RSS_ONLY", "article text was too short to trust")
        return _result(text, "AVAILABLE")
    except urllib.error.HTTPError as exc:
        status = "BLOCKED" if exc.code in {401, 403, 429} else "FAILED"
        return _result("", status, f"HTTP {exc.code}")
    except (OSError, urllib.error.URLError, TimeoutError, ValueError) as exc:
        return _result("", "FAILED", type(exc).__name__)
