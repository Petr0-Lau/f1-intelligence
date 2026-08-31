# Current Metrics

Captured from the running server on 2026-08-31. These are a baseline snapshot, not an SLO or a 24-hour rate.

| Metric | Value | Evidence |
| --- | ---: | --- |
| Contents | 3,510 | `verified` latest production database count at 2026-08-31T02:51Z |
| Stories | 2,542 | `verified` latest production database count at 2026-08-31T02:51Z |
| Claims | 2,624 | `verified` latest production database count at 2026-08-31T02:51Z |
| Story-content links | 2,624 | `verified` latest production database count at 2026-08-31T02:51Z |
| Story-event links | 51 | `verified` latest production database count at 2026-08-31T02:51Z |
| Available full text | 3,209 | `verified` latest production database count at 2026-08-31T02:51Z |
| RSS-only / blocked / failed full text | 100 / 119 / 82 | `verified` latest production database count at 2026-08-31T02:51Z |
| Developing timelines | 19 | `verified` latest production database count at 2026-08-31T02:51Z |
| Duplicate story-content links | 0 | `verified` latest integrity query at 2026-08-31T02:51Z |
| Orphan story/content links | 0 / 0 | `verified` latest integrity query at 2026-08-31T02:51Z |
| RSS source health | 29 healthy, 1 unhealthy ESPN, 0 timeout in latest snapshot | `verified` live source query at 2026-08-31T02:51Z; ESPN interval persisted at 3600s |
| X source health | 1 healthy, 47 disabled per-source entries | `verified` live snapshot at 2026-08-31T02:51Z |
| `/api/health` | 4.98–8.14 ms | `verified` three production localhost samples at 2026-08-31T02:51Z |
| `/api/stories?section=latest&limit=20` | 422–454 ms | `verified` three production localhost samples at 2026-08-31T02:51Z |
| Confirmed Story displays marked unconfirmed | 3 → 0 | `verified` before/after production integrity query |
| Live client first screen | failed → rendered | `verified` desktop and 390px Web QA against real API |
| Exact duplicate paragraphs in heuristic FULLTEXT bodies | 3,710 → 0 | `verified` production scan and post-cleanup query |
| Heuristic body coverage | 2,274 FULLTEXT / 10 MIXED / 258 RSS_ONLY | `verified` current production database snapshot |

Latest source-health observation: `verified` 30 enabled RSS sources include 29 healthy and 1 unhealthy — ESPN (`HTTPError`/empty parsed feed after WAF responses) with a persisted 3600-second interval. This is a current observation, not a daily success rate.

## Headline replay — iteration 015

| Metric | Value | Evidence |
| --- | ---: | --- |
| Generic Chinese titles in remote Latest 50 (stored) | 38 / 50 | `verified` remote API snapshot at 2026-08-31T02:49Z |
| Generic Chinese titles after deterministic replay | 32 / 50 | `verified` same 50 `title_en` values replayed through the deployed heuristic; no database mutation |
| New coverage | Ralf Schumacher, Liam Lawson, Jack Doohan aliases; accident/interview predicates | `verified` focused regression tests and deployed replay samples |
| Historical Stories rewritten | 0 | `verified` deployment only changed future enrichment code |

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
| Members read in current rotation | 1 / 80 | `verified` latest live snapshot at 2026-08-31T02:21:20Z; counters reset on restart |
| Completed full rotations | 0 | `verified` same snapshot; full-list freshness remains unmeasured |
| Oldest unread-member age | 136 seconds | `verified` conservative rotation-start age in the latest live snapshot |
| Request cadence / fallback | unchanged / 0 | `verified` source interval remains 120 seconds, `poll_latency_ms=2038`, and `fallback_count=0` |

## ESPN backoff — iteration 012

| Metric | Value | Evidence |
| --- | ---: | --- |
| Observed ESPN failures in prior two-hour log window | 12 | `verified` repeated empty-feed/WAF failures before deployment |
| ESPN fetch interval | 600 → 3600 seconds | `verified` registry and persisted production source row after restart |
| Post-restart ESPN retries in observation window | 0 | `verified` no new ESPN failure log for approximately four minutes; longer-window reduction remains unmeasured |

## Interrupted enrichment recovery — iteration 013

| Metric | Value | Evidence |
| --- | ---: | --- |
| Pending `relevant=NULL` + empty enrichment rows | 1 → 0 | `verified` production query before/after deployment |
| Relevant Content without Story link | 1 → 0 | `verified` production query before/after deployment |
| Unlinked Content total | 872 | `verified` current query; all 872 are explicit `relevant=0` non-F1 evidence and remain untouched |

## Strong non-F1 context boundary — iteration 014

| Metric | Value | Evidence |
| --- | ---: | --- |
| Marker cards in remote Latest 50 | 3 → 0 | `verified` API sample before/after deployment; Milwaukee Mile/consumer-vehicle titles are hidden at read time |
| Stored Content/Story rows deleted | 0 | `verified` production counts unchanged at 3,494 / 2,540 |
| F1-anchor regression | pass | `verified` Honda/F1 title remains eligible in the focused test |
| Current remote Twikit state | healthy, 0 fallback | `verified` `/api/health` after controlled restart at 2026-08-31T02:36:30Z |

## Not yet measured

- `unverified` 24-hour source success rate, latency, duplicate rate, and breaking-news latency.
- `unverified` AI quality, token use, and cost: the live AI path is currently disabled.
- `unverified` browser and mobile loading distribution: the completed desktop and 390px visual checks are smoke tests, not a performance distribution.
- `unverified` false-negative rate outside the four observed strong non-F1 markers; collect a labelled multilingual sample before expanding the marker list.
