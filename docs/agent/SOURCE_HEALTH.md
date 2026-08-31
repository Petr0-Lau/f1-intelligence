# Source Health

## 2026-08-31 baseline

- `verified` RSS: 27 healthy; 1 HTTP 403; 1 read timeout.
- `verified` X registry: 1 healthy aggregate reader; 47 disabled account-level entries.
- `verified` Twikit primary health: 38 received tweets, 1 new tweet, 37 duplicates, no Agent-Reach fallback after the compatibility deployment.
- `verified` Later before-restart observation reached 117 received tweets and 10 new tweets with no fallback. The latest post-restart counters reset to zero but primary health is healthy.
- `verified` Previous post-restart health snapshot: 137 received, 0 new, 137 duplicates, 1,658 ms poll latency, zero consecutive failures and zero fallback count. This is a single poll, not a full-List freshness measurement.
- `verified` Latest post-instrumentation snapshot at 2026-08-31T01:22:28Z: primary healthy, 80 List members, 3 members read in the current rotation, 0 completed rotations, oldest unread-member age 519 seconds, 52 tweets received (0 new, 52 duplicates), 2,830 ms poll latency, and zero fallback count. This is an observation point; the complete 80-member rotation remains unverified.
- `verified` Latest post-deploy snapshot at 2026-08-31T01:40:41Z: primary healthy, 80 List members, 0 members read in the reset rotation, 0 completed rotations, oldest unread-member age 41 seconds, 2,812 ms poll latency, and zero fallback count. The complete 80-member rotation remains unverified.
- `verified` Latest live snapshot at 2026-08-31T01:45:02Z: primary healthy, 80 List members, 2 members read in the reset rotation, 0 completed rotations, oldest unread-member age 290 seconds, 1,778 ms poll latency, 38 tweets received (0 new, 38 duplicates), and zero fallback count. The complete 80-member rotation remains unverified.
- `verified` ESPN remains unhealthy: live checks observed WAF HTTP 202/403 and an empty parsed feed. A separate `f1-analysis` poll returned HTTP 429 at 2026-08-31T01:20:53Z. NewsOnF1 recovered. Keep both sources enabled pending repeated-rate-limit evidence and a lawful coverage/replacement measurement.
- `unverified` Per-source daily success rates, publication latency, duplication rate, original-reporting rate, and reliability scores.

## Policy

Use current observed success, latency, parse failure, duplication, and editorial value as evidence weights. Do not infer truth from a source score, auto-disable a source from a single failed request, or introduce unauthorized scraping paths.
