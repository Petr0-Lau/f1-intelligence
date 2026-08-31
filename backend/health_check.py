"""Offline health assessment for monitored production risks (ISSUE-001/002/003).

Reads in-process X reader state and the local SQLite source table, and maps
them to a severity score without any live network calls. The optional
``--api`` flag merges a live ``/api/health`` snapshot for deployment checks.

Usage::

    python3 -m backend.health_check --api http://127.0.0.1:8765/api/health [--db PATH] [--json]

Exit codes: 0 healthy, 1 degraded, 2 unhealthy. Designed for
systemd-timer / cron monitoring of ``f1-intelligence.service``.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import urllib.request
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

from backend.config import db_path
from backend.sources.x_reader import status as x_reader_status

HEALTHY = 0
DEGRADED = 1
UNHEALTHY = 2


def assess(x_status: dict[str, Any], source_rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Score the monitored risks from an X status snapshot and source rows.

    ``x_status`` is a ``backend.sources.x_reader.status()`` payload; each
    ``source_row`` is a dict with at least ``id``, ``name``, ``health`` and
    optionally ``last_success_at``. Pure and deterministic for tests.
    """
    findings: list[dict[str, Any]] = []
    severity = HEALTHY

    active = (x_status or {}).get("active_provider")
    primary = (x_status or {}).get("primary_health")
    fallback_count = (x_status or {}).get("fallback_count", 0)
    list_freshness = (x_status or {}).get("list_freshness") or {}
    if active == "agent-reach":
        severity = max(severity, DEGRADED)
        findings.append({
            "id": "ISSUE-001",
            "severity": "degraded",
            "message": f"X primary is not serving; active provider is Agent-Reach (fallback_count={fallback_count})",
        })
    elif primary not in {"healthy", "unknown", None}:
        severity = max(severity, DEGRADED)
        findings.append({
            "id": "ISSUE-001",
            "severity": "degraded",
            "message": f"X primary health is '{primary}' while still the active provider",
        })
    if (x_status or {}).get("consecutive_failures", 0) > 0:
        severity = max(severity, DEGRADED)
        findings.append({
            "id": "ISSUE-001",
            "severity": "degraded",
            "message": f"X primary has {x_status['consecutive_failures']} consecutive failure(s) pending",
        })
    for list_id, info in list_freshness.items():
        if info.get("freshness_mode") == "timeline_unverified":
            severity = max(severity, DEGRADED)
            findings.append({
                "id": "ISSUE-002",
                "severity": "degraded",
                "message": f"List {list_id} is using direct timeline reads; full-list member freshness remains unverified",
            })
            continue
        rotations = info.get("full_rotations_completed", 0)
        oldest = info.get("oldest_member_age_seconds")
        if rotations == 0:
            severity = max(severity, DEGRADED)
            findings.append({
                "id": "ISSUE-002",
                "severity": "degraded",
                "message": f"List {list_id} has not completed one full rotation; full-list freshness remains unmeasured",
            })
        elif oldest is not None and oldest > 3600:
            severity = max(severity, DEGRADED)
            findings.append({
                "id": "ISSUE-002",
                "severity": "degraded",
                "message": f"List {list_id} slowest member waited {oldest}s; rotation-paced freshness is degraded",
            })

    rows = list(source_rows)
    for row in rows:
        if row.get("id") == "espn-f1" and row.get("health") != "healthy":
            severity = max(severity, DEGRADED)
            findings.append({
                "id": "ISSUE-003",
                "severity": "degraded",
                "message": "espn-f1 is not healthy; RSS coverage gap persists (WAF 403/202 or empty feed)",
            })
    not_healthy = [row for row in rows if row.get("health") not in {None, "healthy", "unknown"}]
    if not_healthy:
        names = ", ".join(row.get("name", row.get("id", "?")) for row in not_healthy[:5])
        severity = max(severity, DEGRADED)
        findings.append({
            "id": "ISSUE-003",
            "severity": "degraded",
            "message": f"{len(not_healthy)} RSS source(s) unhealthy: {names}",
        })
    if severity == HEALTHY and not rows:
        findings.append({
            "id": "ISSUE-003",
            "severity": "healthy",
            "message": "no source rows provided; source coverage not assessed",
        })

    return {
        "severity": severity,
        "findings": findings,
        "x_status": {
            "active_provider": active,
            "primary_health": primary,
            "consecutive_failures": (x_status or {}).get("consecutive_failures", 0),
            "fallback_count": fallback_count,
        },
        "sources": {
            "total": len(rows),
            "unhealthy": len(not_healthy),
        },
    }


def _live_api(url: str) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=None, help="SQLite path (default: F1_DB_PATH)")
    parser.add_argument("--api", default=None, help="live /api/health URL to merge, e.g. http://127.0.0.1:8765/api/health")
    parser.add_argument("--json", action="store_true", help="print the assessment as JSON")
    args = parser.parse_args(argv)

    x_status = x_reader_status()
    rows: list[dict[str, Any]] = []
    if args.api:
        try:
            live = _live_api(args.api)
        except (OSError, ValueError) as exc:
            payload = {
                "severity": UNHEALTHY,
                "findings": [{
                    "id": "ISSUE-001",
                    "severity": "unhealthy",
                    "message": f"health API is unreachable: {exc}",
                }],
                "x_status": {},
                "sources": {"total": 0, "unhealthy": 0},
            }
            if args.json:
                print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
            else:
                print("severity=unhealthy (2)")
                print(f"  [ISSUE-001] {payload['findings'][0]['message']}")
            return UNHEALTHY
        x_status = {**x_status, **live.get("x_reader", {})}
    try:
        path = Path(args.db).expanduser() if args.db else db_path()
        resolved = path.resolve()
        connection = sqlite3.connect(
            f"file:{quote(str(resolved))}?mode=ro", uri=True, timeout=5
        )
        connection.row_factory = sqlite3.Row
        rows = [
            dict(row)
            for row in connection.execute(
                "SELECT id, name, health, last_success_at FROM sources WHERE enabled=1"
            ).fetchall()
        ]
        connection.close()
    except Exception as exc:  # pragma: no cover - defensive for cron context
        rows = []
        x_status = {**x_status, "db_error": str(exc)}

    assessment = assess(x_status, rows)
    if args.json:
        print(json.dumps(assessment, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        label = {HEALTHY: "healthy", DEGRADED: "degraded", UNHEALTHY: "unhealthy"}[assessment["severity"]]
        print(f"severity={label} ({assessment['severity']})")
        for finding in assessment["findings"]:
            print(f"  [{finding['id']}] {finding['message']}")
    return assessment["severity"]


if __name__ == "__main__":
    sys.exit(main())
