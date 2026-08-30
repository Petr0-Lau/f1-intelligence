# Current Metrics

Captured from the running server on 2026-08-31. These are a baseline snapshot, not an SLO or a 24-hour rate.

| Metric | Value | Evidence |
| --- | ---: | --- |
| Contents | 2,792 | `verified` database count |
| Stories | 2,167 | `verified` database count |
| Claims | 2,241 | `verified` database count |
| Story-content links | 2,241 | `verified` database count |
| Story-event links | 50 | `verified` database count |
| Available full text | 2,499 | `verified` database count |
| RSS-only / blocked / failed full text | 94 / 117 / 82 | `verified` database count |
| Developing timelines | 19 | `verified` database count |
| Duplicate story-content links | 0 | `verified` integrity query |
| Orphan story/content links | 0 / 0 | `verified` integrity query |
| RSS source health | 27 healthy, 1 HTTP 403, 1 timeout | `verified` one live snapshot |
| X source health | 1 healthy, 47 disabled per-source entries | `verified` one live snapshot |
| `/api/health` | 3.867 ms | `verified` single local-server sample |
| `/api/stories?section=today&limit=20` | 105.092 ms | `verified` single local-server sample |
| Confirmed Story displays marked unconfirmed | 3 → 0 | `verified` before/after production integrity query |
| Live client first screen | failed → rendered | `verified` desktop and 390px Web QA against real API |
| Exact duplicate paragraphs in heuristic FULLTEXT bodies | 3,710 → 0 | `verified` production scan and post-cleanup query |
| Heuristic body coverage | 1,930 FULLTEXT / 8 MIXED / 251 RSS_ONLY | `verified` current production database snapshot |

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

## Not yet measured

- `unverified` 24-hour source success rate, latency, duplicate rate, and breaking-news latency.
- `unverified` AI quality, token use, and cost: the live AI path is currently disabled.
- `unverified` browser and mobile loading distribution: the completed desktop and 390px visual checks are smoke tests, not a performance distribution.
