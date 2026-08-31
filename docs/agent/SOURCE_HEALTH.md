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
- `verified` Iteration 020 found three `f1-analysis` failures in the preceding 24-hour journal window (two prior HTTP failures and HTTP 429 at 2026-08-31T04:02:06Z); its persisted interval changed 1200 → 3600 seconds while the source stayed enabled.
- `verified` After the iteration 020 restart, no new `f1-analysis` failure appeared during the observation window; the source row retained its prior success and 429 failure timestamps, and the interval remained 3600 seconds. Twikit direct timeline remained healthy with zero fallback.
- `verified` At the latest check, 30 sources were enabled and 28 healthy. ESPN remained HTTP 403 at 3600 seconds; NewsOnF1 had recovered to healthy at 3600 seconds.
- `verified` Iteration 022 did not change source adapters or polling. After the controlled restart, 30 sources remained enabled with 28 healthy; ESPN remained HTTP 403 and F1 Analysis remained HTTP 429, both at 3600 seconds. Twikit primary was healthy with 94 tweets observed (1 new, 93 duplicates), zero consecutive failures, zero fallback, and direct List freshness still `timeline_unverified` after one 94-item read.
- `verified` Iteration 023 did not change source adapters or polling. After deployment, 30 sources remained enabled with 28 healthy; ESPN remained HTTP 403 and F1 Analysis remained HTTP 429, both at 3600 seconds. Twikit primary was healthy with 94 tweets observed (0 new, 94 duplicates), zero consecutive failures, zero fallback, and direct List freshness still `timeline_unverified` after a 94-item read.
- `verified` Final health check at 2026-08-31T04:53:11Z: Twikit primary healthy, 282 tweets observed (0 new, 282 duplicates), zero consecutive failures, zero fallback, and three direct timeline reads with 94 items in the last read. Complete List freshness remains unverified.
- `unverified` Per-source daily success rates, publication latency, duplication rate, original-reporting rate, and reliability scores.

- `verified` Iteration 024 source snapshot after restart: 30 sources enabled and 29 healthy; ESPN remains an RSS empty-feed/HTTP 403 failure at the persisted 3600-second interval, while F1 Analysis was healthy at this observation despite its prior HTTP 429 history. Twikit primary remained healthy with 96 tweets observed (0 new, 96 duplicates), zero consecutive failures, zero fallback, and one direct timeline read of 96 items.
- `unverified` Iteration 024 does not establish complete private-List freshness, per-source daily rates, publication latency, duplication rate, original-reporting rate, or reliability scores.

- `verified` Iteration 025 changed no source adapter or polling cadence. Final source snapshot: 30 enabled and 29 healthy; ESPN remains the RSS empty-feed/HTTP 403 failure at the persisted 3600-second interval, while F1 Analysis was healthy at this observation. Twikit primary remained healthy with 96 tweets observed (0 new, 96 duplicates), zero consecutive failures, zero fallback, and one direct List read of 96 items.
- `unverified` Iteration 025 still does not establish complete private-List freshness or daily per-source success, latency, duplication, original-reporting, or reliability rates.
- `verified` Post-round recheck at 2026-08-31T05:56Z found 30 enabled sources and 28 healthy; ESPN remained an empty-feed error and TheJudge13 reported HTTP 429. Twikit was still healthy primary (384 observed, 2 new, 382 duplicates, zero fallback) with four direct List reads and 96 items in the last read.
- `inferred` TheJudge13 429 is a transient source-health signal, not enough evidence for a cadence change; observe a longer window before modifying it.

- `verified` Iteration 026 changed no source adapter or cadence. After deployment, the remote service continued ingesting with Twikit as the primary; the measured duplicate pair came from existing RSS/X evidence and the new classifier added no source request. A later source snapshot still showed ESPN HTTP 403 and TheJudge13 HTTP 429; both remain enabled/observed rather than changed in this round.
- `unverified` Iteration 026 does not establish source recovery, complete private-List freshness, or daily reliability/latency/duplication rates.

- `verified` Iteration 027 changed no source adapter, source priority, or polling cadence. Final snapshot: 30 enabled sources, 29 healthy; ESPN remains the only enabled unhealthy RSS source with HTTP 403 and a 3600-second interval.
- `verified` Twikit remained the primary healthy reader after restart: 97 tweets in the latest direct timeline read, 0 new, 97 duplicates, zero fallback, and `timeline_unverified` List freshness.
- `unverified` Iteration 027 does not establish complete private-List freshness or daily per-source success, latency, duplication, original-reporting, or reliability rates.

- `verified` Iteration 028 changed no source adapter, source priority, or polling cadence. The post-deploy snapshot had 30 enabled sources and 29 healthy; ESPN remained the only enabled unhealthy RSS source with HTTP 403 and a 3600-second interval.
- `verified` Twikit remained the primary healthy reader: 97 tweets in the latest direct timeline read, 0 new, 97 duplicates, zero fallback, and `timeline_unverified` List freshness.
- `unverified` Iteration 028 does not establish complete private-List freshness or daily per-source success, latency, duplication, original-reporting, or reliability rates.

- `verified` Iteration 029 changed no source adapter, source priority, or polling cadence. Final source query remained 30 enabled / 29 healthy; ESPN was the only enabled unhealthy source with `ValueError: feed parsed successfully but contained no entries`.
- `verified` Final Twikit health after restart: primary healthy, 194 tweets observed (2 new, 192 duplicates), zero consecutive failures, zero Agent-Reach fallback, and two direct List reads with 97 items in the latest read. Full List freshness remains `timeline_unverified`.
- `unverified` Iteration 029 does not establish complete private-List freshness or daily per-source success, latency, duplication, original-reporting, or reliability rates.

- `verified` Iteration 030 changed no source adapter, source priority, or polling cadence. Final source query remained 30 enabled / 29 healthy; ESPN was the only enabled unhealthy source with an empty parsed feed (`ValueError`).
- `verified` Final Twikit health after restart: primary healthy, 94 tweets observed (0 new, 94 duplicates), zero consecutive failures, zero Agent-Reach fallback, and one direct List read with 94 items. Full List freshness remains `timeline_unverified`.
- `unverified` Iteration 030 does not establish complete private-List freshness or daily per-source success, latency, duplication, original-reporting, or reliability rates.

## Policy

Use current observed success, latency, parse failure, duplication, and editorial value as evidence weights. Do not infer truth from a source score, auto-disable a source from a single failed request, or introduce unauthorized scraping paths.

## Iteration 031 observation

- `verified` 30 sources were enabled and 29 healthy after deployment; `espn-f1` remained the sole enabled empty-feed error.
- `verified` Twikit remained the active primary: 186 observations, 1 new, 185 duplicates, zero fallback, zero consecutive failures, and `timeline_unverified` freshness. The latest poll was healthy but latency was 16,726 ms; this is a monitor signal, not a new tuning experiment.
- `unverified` Full List freshness, source-level daily success rates, and breaking-news latency remain unmeasured. No source priority or interval changed this iteration.

## Iteration 032 observation

- `verified` The post-deploy source snapshot had 30 enabled RSS sources, 24 healthy, and six error rows from transient TLS/URL timeouts or the existing ESPN empty-feed condition. No source priority, interval, enabled state, or adapter changed in this headline experiment.
- `verified` Twikit remained the active primary with no Agent-Reach fallback; after restart its first poll timed out once, leaving `primary_health=degraded`, `consecutive_failures=1`, and no successful post-restart read in the final snapshot. This is a monitor signal, not evidence to expand requests or switch providers.
- `unverified` Full private-List freshness, per-source daily rates, breaking-news latency, and reliability scores remain unmeasured. The existing `timeline_unverified` boundary is preserved.

- `verified` A later final recheck recorded only 13/30 enabled RSS sources healthy (17 timeout/empty-feed errors) and `backend.health_check --api` returned degraded; this is a live upstream/network snapshot after deployment, not caused by the headline-only change. No automatic source disable, cadence change, or fallback expansion was performed.

## Iteration 033 observation

- `verified` The final source snapshot had 30 enabled RSS sources, 22 healthy, with ESPN's empty feed and seven transient timeout rows. Health improved from the earlier 17/30 snapshot without any source priority, interval, enabled-state, or adapter change.
- `verified` Twikit remained the active primary and recovered healthy after restart: 93 tweets observed (0 new, 93 duplicates), zero consecutive failures, zero fallback, one direct 93-item read, and `timeline_unverified` freshness.
- `unverified` Full private-List freshness, per-source daily rates, breaking-news latency, and reliability scores remain unmeasured. Do not expand requests based on this snapshot.

- `verified` Final post-report recheck kept 30 sources enabled and 29 healthy; ESPN remained the sole empty-feed error. Twikit primary was healthy at 367 observed / 2 new / 365 duplicates, zero fallback, four direct reads (93 items latest), and `timeline_unverified` freshness.

## Iteration 035 observation

- `verified` 30 sources remained enabled and 29 were healthy; ESPN remained the sole enabled error (`feed parsed successfully but contained no entries`) with a 3600-second interval. No source priority, interval, enabled state, or adapter changed this iteration.
- `verified` Twikit remained the active primary after restart: 184 tweets observed, 1 new, 183 duplicates, zero consecutive failures, zero Agent-Reach fallback, two direct 92-item reads, and `timeline_unverified` freshness.
- `unverified` Full private-List freshness, per-source daily rates, breaking-news latency, and reliability scores remain unmeasured. Do not expand requests based on this snapshot.

- `verified` Final post-report recheck kept the same 29/30 RSS health split and Twikit healthy with 184 observed / 1 new / 183 duplicates and zero fallback.

- `verified` Final post-report recheck found 29/30 enabled RSS sources healthy; only ESPN remained an empty-feed error. Twikit had recovered to 186 observed tweets across two direct reads, zero new, zero fallback, and healthy primary status. Full private-List freshness remains unverified.

## Iteration 034 observation

- `verified` 30 sources remained enabled and 29 were healthy; ESPN remained the sole enabled error (`feed parsed successfully but contained no entries`) with a 3600-second interval. No source priority, interval, enabled state, or adapter changed this iteration.
- `verified` Twikit remained the active primary after restart: 91 tweets observed, 0 new, 91 duplicates, zero consecutive failures, zero Agent-Reach fallback, one direct 91-item read, and `timeline_unverified` freshness.
- `unverified` Full private-List freshness, per-source daily rates, breaking-news latency, and reliability scores remain unmeasured. Do not expand requests based on this snapshot.

## Iteration 036 observation

- `verified` 30 sources remained enabled and 29 were healthy; `espn-f1` remained the sole enabled error (`feed parsed successfully but contained no entries`) with a 3600-second interval. No source priority, interval, enabled state, or adapter changed this iteration.
- `verified` Twikit remained the active primary after restart: 92 tweets observed, 0 new, 92 duplicates, zero consecutive failures, zero Agent-Reach fallback, one direct 92-item read, and `timeline_unverified` freshness.
- `unverified` Full private-List freshness, per-source daily rates, breaking-news latency, and reliability scores remain unmeasured. Do not expand requests based on this snapshot.

- `verified` Final post-report recheck kept 29/30 RSS health and Twikit primary healthy with zero fallback; the full List freshness ceiling remains explicitly unverified.

- `verified` Final stopped-round snapshot kept 30 sources enabled and 29 healthy; `espn-f1` remained the sole enabled empty-feed error. Twikit primary was healthy at 644 observed / 3 new / 641 duplicates, seven direct 92-item reads, zero fallback, and `timeline_unverified` freshness.
- `unverified` Full private-List freshness, per-source daily rates, breaking-news latency, and reliability scores remain unmeasured; no cadence or request expansion was made.

- `verified` Final handoff check kept 30 sources enabled and 29 healthy; `espn-f1` remained the sole enabled empty-feed error. Twikit primary was healthy at 735 observed / 5 new / 730 duplicates, eight direct reads with 91 latest items, zero fallback, and `timeline_unverified` freshness.
