from __future__ import annotations

import asyncio
import logging
import os
from typing import Optional

from backend.ingestion import ingest_due_sources


logger = logging.getLogger(__name__)


def _boolean(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _poll_seconds() -> int:
    try:
        rss = int(os.environ.get("F1_RSS_SCHEDULER_POLL_SECONDS", "15"))
        x = int(os.environ.get("X_POLL_INTERVAL_SECONDS", "10"))
        return max(5, min(rss, x, 60))
    except ValueError:
        return 15


def enabled() -> bool:
    return _boolean("F1_RSS_SCHEDULER_ENABLED", True)


def use_ai() -> bool:
    return _boolean("F1_RSS_SCHEDULER_USE_AI", False)


async def _run() -> None:
    while True:
        try:
            result = await asyncio.to_thread(ingest_due_sources, use_ai=use_ai())
            if result["sources"]:
                logger.info(
                    "ingestion scheduler sources=%s fetched=%s new_content=%s new_tweets=%s duplicates=%s new_stories=%s errors=%s",
                    result["sources"], result["fetched"], result["new_content"],
                    result["new_tweets"], result["duplicate_tweets"],
                    result["new_stories"], len(result["errors"]),
                )
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("rss scheduler iteration failed")
        await asyncio.sleep(_poll_seconds())


def start() -> Optional[asyncio.Task]:
    if not enabled():
        logger.info("rss scheduler disabled by F1_RSS_SCHEDULER_ENABLED")
        return None
    return asyncio.create_task(_run(), name="rss-ingest-scheduler")


async def stop(task: Optional[asyncio.Task]) -> None:
    if task is None:
        return
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
