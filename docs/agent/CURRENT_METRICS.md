# Current Metrics

Captured from the running server on 2026-08-31. These are a baseline snapshot, not an SLO or a 24-hour rate.

| Metric | Value | Evidence |
| --- | ---: | --- |
| Contents | 3,493 | `verified` latest production database count at 2026-08-31T01:21Z |
| Stories | 2,538 | `verified` latest production database count at 2026-08-31T01:21Z |
| Claims | 2,620 | `verified` latest production database count at 2026-08-31T01:21Z |
| Story-content links | 2,620 | `verified` latest production database count at 2026-08-31T01:21Z |
| Story-event links | 51 | `verified` latest production database count at 2026-08-31T01:21Z |
| Available full text | 3,192 | `verified` latest production database count at 2026-08-31T01:21Z |
| RSS-only / blocked / failed full text | 100 / 119 / 82 | `verified` latest production database count at 2026-08-31T01:21Z |
| Developing timelines | 19 | `verified` latest production database count at 2026-08-31T01:21Z |
| Duplicate story-content links | 0 | `verified` latest integrity query |
| Orphan story/content links | 0 / 0 | `verified` latest integrity query |
| RSS source health | 27 healthy, 1 HTTP 403, 1 timeout | `verified` one live snapshot |
| X source health | 1 healthy, 47 disabled per-source entries | `verified` one live snapshot |
| `/api/health` | 7.409 ms | `verified` single production localhost sample at 2026-08-31T01:21Z |
| `/api/stories?section=latest&limit=20` | 151.105 ms | `verified` single production localhost sample at 2026-08-31T01:21Z |
| Confirmed Story displays marked unconfirmed | 3 → 0 | `verified` before/after production integrity query |
| Live client first screen | failed → rendered | `verified` desktop and 390px Web QA against real API |
| Exact duplicate paragraphs in heuristic FULLTEXT bodies | 3,710 → 0 | `verified` production scan and post-cleanup query |
| Heuristic body coverage | 1,930 FULLTEXT / 8 MIXED / 251 RSS_ONLY | `verified` current production database snapshot |

Latest source-health observation: `verified` 29 enabled RSS sources include 27 healthy and 2 unhealthy — ESPN (`ValueError`, empty parsed feed after WAF responses) and F1 Analysis (HTTP 429 at 2026-08-31T01:20:53Z). This is a current observation, not a daily success rate.

## Current snapshot — iteration 005

| Metric | Value | Evidence |
| --- | ---: | --- |
| Enabled / healthy sources | 30 / 29 | `verified` production database snapshot |
| Contents / Stories | 2,824 / 2,190 | `verified` production database snapshot |
| Blank Story bodies | 0 | `verified` production integrity query |
| Generic heuristic titles | 1,820 / 2,190 (83.1%) | `verified` production title query |
| Distinct Chinese Story titles | 168 | `verified` production title query |
| New-content relevance replay | 29 of 2,264 previously accepted items rejected | `verified` read-only production-database replay of the new rule |
| Latest-card generic-title presentation benchmark | 45 / 50 generic cards; 45 had an existing source title | `verified` production API snapshot |
| Generic-card repeated dek, after experiment 006 | observed → not present | `verified` desktop and 390px Browser QA against the real API |
| Standalone Indy cards in today top 30 | 2 → 0 | `verified` local API before/after experiment 010 and 390px Browser QA |
| Historic Stories hidden by conservative non-F1 read guard | 0 → 5 | `verified` read-only local database replay; stored content and Story evidence unchanged |
| Euro RX cards in today top 30 | 1 → 0 | `verified` local API and remote API before/after experiment 011 |
| Historic Stories hidden by non-F1 read guard after Euro RX markers | 5 → 8 | `verified` read-only local database replay; three Euro RX rows added to the existing five hidden rows |

## Exact-title de-duplication baseline — iteration 007

| Metric | Value | Evidence |
| --- | ---: | --- |
| Historical cross-source, exact-title groups split across Stories | 51 groups / 102 Content rows | `verified` read-only production query |
| Groups eligible for the new exact-title guard | 43 / 51 | `verified` production replay of token, entity, and broad-title guards |
| Current-display replay candidates returning `SAME_STORY` | 38 / 51 | `verified` lower bound; later Story display updates hide five original titles, so this is not a historic repair count |
| Historical Story merges performed | 0 | `verified` no migration or production data update |

## Twikit full-List freshness instrumentation — iteration 009

| Metric | Value | Evidence |
| --- | ---: | --- |
| List members observed | 80 | `verified` first live `/api/health` snapshot after deployment at 2026-08-31T01:15:52Z |
| Members read in current rotation | 0 / 80 | `verified` latest post-experiment live snapshot at 2026-08-31T01:51:21Z; counters reset on restart |
| Completed full rotations | 0 | `verified` same snapshot; full-list freshness remains unmeasured |
| Oldest unread-member age | 45 seconds | `verified` conservative rotation-start age in the latest post-experiment snapshot |
| Request cadence / fallback | unchanged / 0 | `verified` source interval remains 120 seconds, `poll_latency_ms=2694`, and `fallback_count=0` |

## Not yet measured

- `unverified` 24-hour source success rate, latency, duplicate rate, and breaking-news latency.
- `unverified` AI quality, token use, and cost: the live AI path is currently disabled.
- `unverified` browser and mobile loading distribution: the completed desktop and 390px visual checks are smoke tests, not a performance distribution.
