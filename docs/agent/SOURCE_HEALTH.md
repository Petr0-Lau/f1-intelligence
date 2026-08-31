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
- `verified` Pre-017, ESPN remained unhealthy (WAF HTTP 202/403 and empty parsed feed), while a separate `f1-analysis` poll returned HTTP 429 at 2026-08-31T01:20:53Z and NewsOnF1 had one recovered check. Keep both sources enabled pending repeated-rate-limit evidence and a lawful coverage/replacement measurement.
- `verified` After repeated ESPN failures in the prior two-hour window, the registry and persisted source row now use a 3600-second interval (from 600); the source remains enabled. No new ESPN failure was logged during the approximately four-minute post-restart observation window, so the longer-term reduction is not yet measured.
- `verified` Latest Twikit `/api/health` at 2026-08-31T02:02:11Z: primary healthy, 80 List members, 0/80 reads, 0 completed rotations, oldest unread-member age 61 seconds, 0 tweets received in that poll, 4164 ms latency, and zero fallback. Full-list freshness remains unverified.
- `verified` Latest Twikit `/api/health` at 2026-08-31T02:21:20Z: primary healthy, 80 List members, 1/80 reads, 0 completed rotations, oldest unread-member age 136 seconds, 19 tweets received (0 new, 19 duplicates), 2038 ms latency, and zero fallback. Full-list freshness remains unverified.
- `verified` Latest Twikit `/api/health` after iteration 014 restart at 2026-08-31T02:36:30Z: primary healthy, 80 List members, 0/80 reads in the reset rotation, 0 completed rotations, oldest unread-member age 125 seconds, 0 tweets received, 4,423 ms latency, and zero fallback. The List timeline 404 compatibility log is expected; full-list freshness remains unverified.
- `verified` At the same post-deploy observation, enabled RSS health was 29 healthy / 1 unhealthy ESPN. ESPN's persisted interval remains 3600 seconds and no new failure appeared in the 30-minute post-deploy window.
- `verified` Iteration 015 post-restart snapshot at 2026-08-31T02:51:30Z: Twikit remained the active healthy primary with 182 tweets observed since restart (16 new, 166 duplicates), 1,769 ms poll latency, zero consecutive failures, and zero Agent-Reach fallback. The List-freshness payload was empty in this process snapshot; complete private-List freshness remains unverified.
- `verified` The same live source query found 30 enabled RSS sources: 29 healthy and ESPN unhealthy with its persisted 3600-second interval; ESPN's last failure remains 2026-08-31T01:58:37Z.
- `verified` Latest observation at 2026-08-31T02:59Z found 28 of 30 enabled RSS sources healthy. ESPN returned HTTP 403 (still on the 3600-second interval); NewsOnF1 had one read timeout after a prior success at 02:38:33Z and remains enabled at its existing 1200-second interval. One timeout is insufficient evidence for a new backoff.
- `verified` Twikit remained primary healthy at 2026-08-31T02:58:05Z with 455 tweets observed since restart (16 new, 439 duplicates), 1,963 ms poll latency, and zero fallback. The full List rotation remains unverified.
- `verified` Iteration 017 observed a 20.6s NewsOnF1 application-path read timeout plus slow/empty direct probes. The source remains enabled with a persisted 3600-second interval (previously 1200s); no immediate retry appeared after restart.
- `verified` Latest post-restart Twikit snapshot at 2026-08-31T03:15:27Z: primary healthy, 184 tweets received (0 new, 184 duplicates), 6,398 ms poll latency, zero consecutive failures, and zero Agent-Reach fallback. Full List freshness remains unverified.
- `verified` Latest source query at 2026-08-31T03:17Z: 28/30 enabled RSS sources healthy; ESPN remains HTTP 403 and NewsOnF1 remains timeout state with a prior success.
- `verified` Iteration 018 changed only deterministic headline enrichment; source adapters and polling cadence were unchanged. After restart, Twikit remained primary healthy at 2026-08-31T03:29:16Z with 94 duplicate tweets, 0 new, and zero fallback.
- `verified` The post-deploy source query still reports 28/30 enabled RSS sources healthy; ESPN remains HTTP 403 and NewsOnF1 remains a timeout state at the persisted 3600-second interval.
- `verified` Iteration 019 pre-change remote health at 2026-08-31T03:42:16Z showed Twikit primary healthy, 658 tweets received (2 new, 656 duplicates), 5,032 ms poll latency, zero fallback, and an empty `list_freshness` payload while the enabled List source continued polling every 120 seconds.
- `verified` Iteration 019 post-deploy snapshots at 2026-08-31T03:50:48Z and 03:52:58Z reported direct timeline mode for List `2094098167780557253`: 1 then 2 timeline reads, 94 parsed items per read, Twikit healthy primary, 188 duplicate tweets total, and zero fallback. This confirms the observation path, not complete member coverage.
- `verified` The current source query has 30 enabled sources, 28 healthy, with ESPN HTTP 403 and NewsOnF1 read timeout; both remain enabled at the persisted 3600-second interval.
- `unverified` Per-source daily success rates, publication latency, duplication rate, original-reporting rate, and reliability scores.

## Policy

Use current observed success, latency, parse failure, duplication, and editorial value as evidence weights. Do not infer truth from a source score, auto-disable a source from a single failed request, or introduce unauthorized scraping paths.
