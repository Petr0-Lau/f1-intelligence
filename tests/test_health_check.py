import json

from backend.db.core import connect, migrate
from backend.health_check import DEGRADED, HEALTHY, assess, main


def _x_status(**overrides):
    status = {
        "active_provider": "twikit",
        "primary_health": "healthy",
        "consecutive_failures": 0,
        "fallback_count": 0,
        "list_freshness": {},
    }
    status.update(overrides)
    return status


def _sources(*rows):
    defaults = {"id": "rss-a", "name": "RSS A", "health": "healthy", "last_success_at": "2026-08-29T00:00:00+00:00"}
    result = []
    for row in rows:
        merged = dict(defaults)
        merged.update(row)
        result.append(merged)
    return result


def test_healthy_router_and_sources_score_zero():
    assessment = assess(_x_status(), _sources({"id": "espn-f1", "health": "healthy"}))
    assert assessment["severity"] == HEALTHY
    assert assessment["sources"]["unhealthy"] == 0
    assert not [f for f in assessment["findings"] if f["severity"] != "healthy"]


def test_issue_001_agent_reach_fallback_is_degraded():
    assessment = assess(_x_status(active_provider="agent-reach", fallback_count=2), _sources())
    assert assessment["severity"] == DEGRADED
    assert any(finding["id"] == "ISSUE-001" for finding in assessment["findings"])


def test_issue_001_consecutive_failures_are_degraded():
    assessment = assess(_x_status(primary_health="degraded", consecutive_failures=2), _sources())
    assert assessment["severity"] == DEGRADED
    assert any(finding["id"] == "ISSUE-001" for finding in assessment["findings"])


def test_issue_002_unmeasured_rotation_is_degraded():
    status = _x_status(list_freshness={"private-list": {
        "member_count": 40,
        "members_read_this_rotation": 3,
        "full_rotations_completed": 0,
        "current_rotation_started_at": "2026-08-29T00:00:00+00:00",
        "oldest_member_age_seconds": 900,
    }})
    assessment = assess(status, _sources())
    assert assessment["severity"] == DEGRADED
    assert any(finding["id"] == "ISSUE-002" for finding in assessment["findings"])


def test_issue_002_direct_timeline_is_degraded():
    status = _x_status(list_freshness={"private-list": {
        "freshness_mode": "timeline_unverified",
        "timeline_reads": 4,
        "timeline_items_last_read": 94,
    }})
    assessment = assess(status, _sources())
    assert assessment["severity"] == DEGRADED
    assert any("direct timeline" in finding["message"] for finding in assessment["findings"])


def test_issue_003_espn_gap_is_degraded():
    assessment = assess(_x_status(), _sources({"id": "espn-f1", "health": "unhealthy"}))
    assert assessment["severity"] == DEGRADED
    assert any(finding["id"] == "ISSUE-003" for finding in assessment["findings"])


def test_main_reports_healthy_json(tmp_path):
    connection = connect(tmp_path / "f1.db")
    migrate(connection)
    for source_id in ("x-one", "espn-f1"):
        connection.execute(
            """INSERT INTO sources
               (id, name, type, homepage, feed_url, language, country, tier, enabled, health)
               VALUES (?, ?, 'twitter', 'https://x.com', 'https://x.com', 'en', 'GLOBAL', 'SPECIALIST_MEDIA', 1, 'healthy')""",
            (source_id, source_id),
        )
    connection.close()

    exit_code = main(["--db", str(tmp_path / "f1.db"), "--json"])
    assert exit_code == 0


def test_main_reports_unhealthy_when_api_is_unreachable(monkeypatch, capsys):
    monkeypatch.setattr("backend.health_check._live_api", lambda _url: (_ for _ in ()).throw(OSError("down")))

    exit_code = main(["--api", "http://127.0.0.1:8765/api/health", "--json"])

    assert exit_code == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload["severity"] == 2
    assert payload["findings"][0]["id"] == "ISSUE-001"
