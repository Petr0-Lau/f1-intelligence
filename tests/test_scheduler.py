from datetime import datetime, timedelta, timezone

from backend.ingestion import _source_due
from backend.sources.registry import SOURCES


def _row(last_success_at=None, last_failure_at=None, interval=300):
    return {
        "last_success_at": last_success_at,
        "last_failure_at": last_failure_at,
        "fetch_interval_seconds": interval,
    }


def test_source_due_uses_latest_result_and_configured_interval():
    now = datetime(2026, 8, 29, 0, 0, tzinfo=timezone.utc)
    assert _source_due(_row(), now)
    recent = (now - timedelta(seconds=299)).isoformat()
    assert not _source_due(_row(last_success_at=recent), now)
    due = (now - timedelta(seconds=300)).isoformat()
    assert _source_due(_row(last_success_at=due), now)
    failed_recently = (now - timedelta(seconds=10)).isoformat()
    old_success = (now - timedelta(seconds=900)).isoformat()
    assert not _source_due(_row(old_success, failed_recently), now)


def test_espn_failure_interval_is_bounded():
    espn = next(source for source in SOURCES if source.id == "espn-f1")
    assert espn.fetch_interval_seconds == 3600


def test_newsonf1_timeout_interval_is_bounded():
    source = next(source for source in SOURCES if source.id == "newsonf1")
    assert source.fetch_interval_seconds == 3600


def test_f1_analysis_rate_limit_interval_is_bounded():
    source = next(source for source in SOURCES if source.id == "f1-analysis")
    assert source.fetch_interval_seconds == 3600
