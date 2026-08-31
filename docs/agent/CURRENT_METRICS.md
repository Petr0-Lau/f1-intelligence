# Current Metrics

Captured from the running server on 2026-08-31T03:31Z. These are a baseline snapshot, not an SLO or a 24-hour rate.

| Metric | Value | Evidence |
| --- | ---: | --- |
| Contents | 3,517 | `verified` latest production database count at 2026-08-31T03:31Z |
| Stories | 2,543 | `verified` latest production database count at 2026-08-31T03:31Z |
| Claims | 2,625 | `verified` latest production database count at 2026-08-31T03:31Z |
| Story-content links | 2,625 | `verified` latest production database count at 2026-08-31T03:31Z |
| Story-event links | 51 | `verified` latest production database count at 2026-08-31T03:31Z |
| Available full text | 3,215 | `verified` latest production database count at 2026-08-31T03:31Z |
| RSS-only / blocked / failed full text | 100 / 120 / 82 | `verified` latest production database count at 2026-08-31T03:31Z |
| Developing timelines | 19 | `verified` latest production database count at 2026-08-31T03:31Z |
| Duplicate story-content links | 0 | `verified` latest integrity query at 2026-08-31T03:31Z |
| Orphan story/content links | 0 / 0 | `verified` latest integrity query at 2026-08-31T03:31Z |
| RSS source health | 28 healthy, 2 unhealthy (ESPN and NewsOnF1) | `verified` live source query at 2026-08-31T03:31Z; both intervals persisted at 3600s |
| X source health | 1 healthy, 47 disabled per-source entries | `verified` live snapshot at 2026-08-31T03:29Z |
| `/api/health` | 14.64–15.41 ms | `verified` five production localhost samples at 2026-08-31T03:30Z |
| `/api/stories?section=latest&limit=20` | 428.55–518.86 ms | `verified` five production localhost samples at 2026-08-31T03:30Z |
| Confirmed Story displays marked unconfirmed | 3 → 0 | `verified` before/after production integrity query |
| Live client first screen | failed → rendered | `verified` desktop and 390px Web QA against real API |
| Exact duplicate paragraphs in heuristic FULLTEXT bodies | 3,710 → 0 | `verified` production scan and post-cleanup query |
| Heuristic body coverage | 2,274 FULLTEXT / 10 MIXED / 259 RSS_ONLY | `verified` current production database snapshot at 2026-08-31T03:31Z |

Latest source-health observation: `verified` at 2026-08-31T03:31Z, 30 enabled RSS sources include 28 healthy and 2 unhealthy — ESPN (`HTTPError`/empty parsed feed after WAF responses) and NewsOnF1 (`TimeoutError` after a prior success), both with persisted 3600-second intervals. This is a current observation, not a daily success rate.

## NewsOnF1 timeout backoff — iteration 017

| Metric | Value | Evidence |
| --- | ---: | --- |
| Application-path fetch probe | 20.6s read timeout | `verified` remote `backend.sources.rss.fetch` probe at 2026-08-31T03:00Z; direct feed probes were also slow/empty |
| NewsOnF1 interval | 1200 → 3600 seconds | `verified` registry, deployed service, and persisted production source row |
| Expected invalid attempts per two hours | ≤6 → ≤2 | `inferred` scheduler ceiling from the interval change; long-run count remains unmeasured |
| Source disabled / data deleted | 0 / 0 | `verified` source remains enabled and production counts were not mutated |

## Japanese headline coverage — iteration 018

| Metric | Value | Evidence |
| --- | ---: | --- |
| Stored generic titles in fixed remote Latest 50 | 38 / 50 | `verified` post-deploy API sample; historical Stories were not rewritten |
| Generic titles after deterministic replay | 32 → 28 / 50 | `verified` same 50 `title_en` values; incremental change from iteration 015 baseline |
| Generic fallback rate | 64% → 56% | `verified` fixed replay; 4 additional titles became specific |
| Provider calls / database mutations | 0 / 0 | `verified` heuristic-only code path and unchanged Story count |

## Direct List freshness state — iteration 019

| Metric | Value | Evidence |
| --- | ---: | --- |
| Pre-change Twikit counters | 658 received / 2 new / 656 duplicates | `verified` remote `/api/health` at 2026-08-31T03:42:16Z; `list_freshness` was empty |
| Post-change direct timeline state | `timeline_unverified`, 1 then 2 reads, 94 items/read | `verified` remote `/api/health` at 03:50:48Z and 03:52:58Z after deployment |
| Twikit fallback / primary health | 0 / healthy | `verified` same post-deploy snapshots |
| Enabled / healthy sources | 30 / 28 | `verified` live `/api/sources`; ESPN HTTP 403 and NewsOnF1 timeout remain enabled at 3600s |
| Contents / Stories / Claims | 3,520 / 2,545 / 2,627 | `verified` remote SQLite snapshot at approximately 2026-08-31T03:53Z |
| Story-content links / Story-event links | 2,627 / 51 | `verified` same snapshot |
| Full-text status AVAILABLE / BLOCKED / FAILED / RSS_ONLY | 3,218 / 120 / 82 / 100 | `verified` same snapshot |
| Duplicate links / orphan Stories / relevant-unlinked Content | 0 / 0 / 0 | `verified` integrity queries |
| `/api/health` latency | 4.31–38.24 ms (median 4.41 ms) | `verified` five remote localhost samples |
| `/api/stories?section=latest&limit=20` latency | 420.05–593.42 ms (median 426.90 ms) | `verified` five remote localhost samples |
| Local validation | 75 tests, compileall, mobile typecheck | `verified` no provider or database mutation |

## F1 Analysis rate-limit backoff — iteration 020

| Metric | Value | Evidence |
| --- | ---: | --- |
| `f1-analysis` failures in prior 24h | 3 | `verified` remote journal at 2026-08-31T12:02:06+08:00; latest was HTTP 429 |
| Fetch interval | 1200 → 3600 seconds | `verified` registry, deployed source row, and post-restart API |
| Source state | enabled; prior success retained | `verified` `/api/sources` after deployment |
| New failures after restart | 0 in observation window | `verified` journal since the 020 restart |
| Twikit fallback / primary | 0 / healthy | `verified` post-deploy `/api/health`; direct timeline `timeline_unverified` remained visible |
| Database integrity | 0 duplicate links / 0 orphan Stories / 0 relevant-unlinked Content | `verified` remote read-only query |
| API latency | health 4.04–5.36 ms; stories 418.96–594.93 ms | `verified` five localhost samples each |
| Local / deployed tests | 77 / 57 passed; compileall and mobile typecheck passed | `verified` regression checks |

## Headline replay — iteration 015

| Metric | Value | Evidence |
| --- | ---: | --- |
| Generic Chinese titles in remote Latest 50 (stored) | 38 / 50 | `verified` remote API snapshot at 2026-08-31T02:49Z |
| Generic Chinese titles after deterministic replay | 32 / 50 | `verified` same 50 `title_en` values replayed through the deployed heuristic; no database mutation |
| New coverage | Ralf Schumacher, Liam Lawson, Jack Doohan aliases; accident/interview predicates | `verified` focused regression tests and deployed replay samples |
| Historical Stories rewritten | 0 | `verified` deployment only changed future enrichment code |

## Mixed body fallback — iteration 016

| Metric | Value | Evidence |
| --- | ---: | --- |
| `MIXED`-coverage Stories | 10 | `verified` production query at 2026-08-31T02:59Z |
| Bodies beginning with generic summary | 10 / 10 | `verified` read-only production query |
| Candidate replay with available sources | 10 / 10 longer, 0 accepted | `verified` read-only replay; raw feed boilerplate and one unrelated MotoGP excerpt caused rejection |
| Production bodies rewritten | 0 | `verified` rejected experiment made no database or code change |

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

## Heuristic entity-boundary follow-up

| Metric | Value | Evidence |
| --- | ---: | --- |
| False `Spa-Francorchamps` entity in fixed Spanish title replay | 1 → 0 | `verified` same remote Latest-50 replay before/after `ff012de` |
| Stored Story/Content rows rewritten | 0 | `verified` code path changed only future deterministic enrichment |

## Category-aware Today ranking — iteration 021

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Production Stories with stored `importance_score=0.5` | 2,547 / 2,547 | unchanged | `verified` read-only database/API check; no backfill performed |
| Generic-title cards in Today top 20 | 16 / 20 | 11 / 20 | `verified` fixed remote sample before/after deployment |
| Today top-20 category mix | BREAKING 11, DRIVER 5, TEAM 2, RACE_WEEKEND 1, TECHNICAL 1 | DRIVER 11, TECHNICAL 3, FIA 3, TEAM 2, RACE_WEEKEND 1 | `verified` same API sample |
| Distinct computed scores in Today top 100 | 94 | 99 | `verified` API replay; stored importance remains the default |
| Database integrity (duplicate links / orphan Stories / relevant-unlinked Content) | 0 / 0 / 0 | 0 / 0 / 0 | `verified` remote query after restart |
| Latest API latency median (20 rows) | 429.16 ms | 429.31 ms | `verified` five-sample baseline vs stabilized post-deploy sample; no regression established |

## Broadcaster-brand non-F1 boundary — iteration 022

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Explicit IndyCar/Milwaukee/MotoGP/Formula E/NASCAR marker cards in remote Latest 100 | 1 | 0 | `verified` same API sample before/after deployment; the removed row was a SkySportsF1 IndyCar/Milwaukee promotion |
| F1 crossover guard | pass | pass | `verified` focused regression keeps `@SkySportsF1: F1 qualifying is live from Monza` and Hadjar/MotoGP crossover items eligible |
| Database integrity (duplicate links / orphan Stories / relevant-unlinked Content) | 0 / 0 / 0 | 0 / 0 / 0 | `verified` remote read-only query after restart |
| Remote deployed tests | — | 59 passed | `verified` full `.venv/bin/python -m pytest -q`; 4 known FastAPI deprecation warnings |

## Social-promotion ranking guard — iteration 023

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Obvious promotion cards in Today top 20 | 1 | 0 | `verified` fixed remote API sample before/after deployment |
| Obvious promotion cards in Today top 100 | 10 | 1 | `verified` same remote sample; narrow marker guard leaves one less-explicit promo candidate |
| Generic-title cards in Today top 100 | 75 | 72 | `verified` same remote API sample; the guard changes order only |
| Generic-title cards in Today top 20 | 10 | 9 | `verified` same remote API sample |
| Database integrity (duplicate links / orphan Stories / relevant-unlinked Content) | 0 / 0 / 0 | 0 / 0 / 0 | `verified` remote read-only query after restart |
| Remote full tests / local full tests | — | 60 / 80 passed | `verified` test suites; 4 known FastAPI deprecation warnings |

The experiment is a narrow ranking heuristic, not a complete social-intent classifier. Latest remains freshness ordered, and broader multilingual promotion recall is `unverified`.

## Heuristic body language guard — iteration 024

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Heuristic `FULLTEXT` Stories | 2,282 | 2,282 | `verified` remote read-only database scan; no rows rewritten |
| Heuristic `FULLTEXT` bodies with ASCII-letter ratio ≥25% | 2,280 (99.9%) | 2,280 (99.9%) | `verified` same stored rows; this measures the problem, not a mutation |
| Median ASCII-letter ratio in heuristic `FULLTEXT` bodies | 0.837 | 0.837 | `verified` remote read-only scan |
| Replay-eligible bodies with ASCII-letter ratio ≥50% | 2,219 | 0 displayed from non-live `FULLTEXT` rows | `verified` API `today&limit=100`: 77 non-live `FULLTEXT` items, 0 at ≥25% or ≥50% |
| First Story body | source-language claim text | conservative Chinese summary + coverage note | `verified` remote API and real Expo Web Story-detail DOM |
| Today API latency median (20 sequential requests) | 441.78 ms | 451.79 ms | `verified` localhost sample after final deployment; no material regression established |
| Database integrity (duplicate links / orphan Stories / relevant-unlinked Content) | 0 / 0 / 0 | 0 / 0 / 0 | `verified` remote read-only query |
| Test / compile status | — | 82 local + 66 remote passed; compileall passed; mobile typecheck passed | `verified` |

The guard intentionally leaves live-provider output and stored historical evidence unchanged. The conservative body can reduce information density until a bounded AI budget is approved.

## Observed English headline phrase coverage — iteration 025

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Generic titles in fixed remote Today 100 | 76 | 71 | `verified` same observed sample before/after display deployment; sample drift from scheduler is possible |
| Generic titles in fixed remote Today top 20 | 12 | 7 | `verified` same observed sample before/after display deployment |
| Production content-title replay, generic heuristic outputs | 2,930 / 3,534 | 2,922 / 3,534 | `verified` remote read-only replay; 8 fewer generic outputs from four phrase families |
| First Story title and lead | generic title + generic lead | specific Chinese title + aligned lead | `verified` remote API and real Expo Web DOM |
| Today API latency median | 451.79 ms | 463.22 ms | `verified` stabilized 12-request localhost samples; no material regression established |
| Latest API latency median | ~460 ms | 460.48 ms | `verified` stabilized 12-request localhost samples |
| Database integrity (duplicate links / orphan Stories / relevant-unlinked Content) | 0 / 0 / 0 | 0 / 0 / 0 | `verified` remote read-only query |
| Test / compile status | — | 84 local + 66 remote passed; compileall and mobile typecheck passed | `verified` |

The display path is intentionally limited to four measured phrase families. Broader multilingual semantic headline quality remains `unverified` and AI remains disabled.

## Post-round source recheck — 2026-08-31T05:56Z

| Metric | Value | Evidence |
| --- | ---: | --- |
| Enabled / healthy sources | 30 / 28 | `verified` live `/api/sources` query; ESPN empty-feed error and TheJudge13 HTTP 429 are the two enabled failures |
| Twikit primary | 384 observed / 2 new / 382 duplicates / 0 fallback | `verified` live `/api/health`; four direct List reads, 96 items in the last read, `timeline_unverified` |
| Database counts | 3,537 Contents / 2,553 Stories / 2,637 Claims / 2,637 Story-content links / 51 Story-event links | `verified` remote read-only query |

The source recheck is a point-in-time observation. It does not justify changing TheJudge13 cadence or claiming complete List freshness.

## Observed cross-source Story split — iteration 026

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Distinct Stories for the measured `power and influence` report | 2 | 2 historic rows retained | `verified` production query; the article and social post remain separate because no historical merge was performed |
| Pair classifier relationship | `RELATED_STORY` / 0.542 | `SAME_STORY` / 0.99 | `verified` remote replay of the two real Content rows |
| Read-only attach replay | new Story would be created | existing Story selected, `BACKGROUND` link | `verified` temporary in-memory copy of production DB; no production mutation |
| Homepage duplicate cards | 2 visible Norris cards | 2 historic cards still visible | `verified` real Expo Web DOM; future intake is protected, historic display is intentionally unchanged |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate links / orphan Stories / relevant-unlinked Content after deployment |
| Test / compile status | — | 86 local + 70 remote passed; compileall and mobile typecheck passed | `verified` |

The guard is intentionally limited to the single measured phrase and two-entity agreement. Broader fuzzy clustering remains `unverified` and requires a labelled benchmark.

## Accident headline accuracy guard — iteration 027

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Fixed real accident/injury title sample | 15 | 15 | `verified` same production Content IDs replayed read-only before/after deployment |
| Invented default race context (`在大奖赛发生事故`) | 8 | 0 | `verified` deterministic replay; no source or database writes |
| `injured`-only false accident titles | 2 | 0 | `verified` replay of two real Hadjar headlines |
| `hospital` substring triggering strategy title | 1 | 0 | `verified` replay of a real Katsuta headline |
| Idiomatic `by accident` classified as a crash | 1 | 0 | `verified` replay of a real X headline |
| Explicit Dutch GP crash retained as event-specific accident | pass | pass | `verified` regression title |
| API Today / Latest median latency | — | 475.41 / 471.53 ms | `verified` six sequential localhost requests after deployment; no API code changed |
| Database integrity (duplicate links / orphan Stories / relevant-unlinked Content) | 0 / 0 / 0 | 0 / 0 / 0 | `verified` remote read-only query |
| Test / compile status | — | 86 local + 70 remote passed; compileall and mobile typecheck passed | `verified` |

The replay fixes observed false claims in the deterministic headline path. Broader multilingual accident semantics and live-provider quality remain `unverified`; no historic title backfill was attempted.

## Observed Verstappen silly-season headline coverage — iteration 028

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Today API sample | 30 cards | 30 cards | `verified` same remote `/api/stories?section=today&limit=30` sample |
| Generic title count (all generic fallback patterns) | 16 | 14 | `verified` display replay and post-deploy API response; two exact `silly season` cards became specific |
| Specific title | — | `马克斯·维斯塔潘新合同或令车手市场趋于平静` | `verified` deterministic replay of two real source headlines |
| Stored Story/Content counts | 2,564 / 3,554 before observation | 2,564 / 3,556 after scheduler observation | `verified` remote read-only query; no Story or title rewrite |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate links / orphan Stories / relevant-unlinked Content |
| API latency (Today / Latest / Developing) | — | 468.03 / 471.56 / 465.52 ms medians | `verified` six sequential localhost requests per section |
| Test status | — | 86 local + 70 remote; compileall and mobile typecheck passed | `verified` |

The gate is intentionally limited to the exact observed wording. It is a display/future-intake improvement, not a claim of general Chinese headline accuracy.

## Observed Norris contract headline coverage — iteration 029

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Today API sample | 30 cards | 30 cards | `verified` same remote `/api/stories?section=today&limit=30` sample after deployment |
| Generic title count | 14 | 12 | `verified` deterministic display replay and post-deploy API response |
| Specific Norris contract titles | 0 in the measured pair | 2 | `verified` `兰多·诺里斯新合同折射F1车手市场趋于沉寂`; `兰多·诺里斯确认签署迈凯伦新合同前曾获其他车队兴趣` |
| Stored Contents / Stories | 3,556 / 2,564 | 3,558 / 2,565 | `verified` remote read-only counts; scheduler added evidence, no title rewrite |
| Claims / Story-content / Story-event links | 2,650 / 2,650 / 51 | 2,651 / 2,651 / 51 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` orphan Stories / orphan Story-content links / duplicate relation check |
| API median latency (Today / Latest / Developing) | — | 471.492 / 470.923 / 466.325 ms | `verified` six sequential remote localhost requests per section |
| Test status | — | 86 local + 70 remote; compileall and mobile typecheck passed | `verified` |

The gate is intentionally limited to the two observed Norris phrase families. It does not backfill historic Story titles or establish broad semantic headline quality.

## Observed Lawson cross-source duplicate protection — iteration 030

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Real Lawson/Red Bull Stories for one observed event | 3 historic Stories | 3 historic Stories | `verified` production rows preserved; no risky historical merge |
| Stored-entity pair classification (RSS ↔ X List) | `RELATED_STORY` / 0.333 | `SAME_STORY` / 0.99 | `verified` six directional replays against real production titles |
| Read-only attach replay | no measured guard match | existing `story_ecc56e9adb45`, `BACKGROUND`, 0 new Stories | `verified` in-memory database copy; transaction rolled back |
| Today generic titles (100-card sample) | 67 | 67 | `verified` unchanged; this experiment targets future Story attachment, not display reparsing |
| Stored Contents / Stories | 3,561 / 2,567 | 3,568 / 2,571 | `verified` remote read-only counts; scheduler observed new evidence during the window |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate Story-content pairs / orphan Stories / orphan Story-content links |
| API median latency (Today / Latest / Developing) | — | 476.580 / 469.531 / 476.911 ms | `verified` six sequential remote localhost requests per section |
| Test status | — | 87 local + 71 remote; compileall and mobile typecheck passed | `verified` |

The guard remains limited to the measured phrase plus two concrete entities and title overlap; historic rows are intentionally not rewritten.

## Multilingual Antonelli headline coverage — iteration 031

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Real Today sample | 100 cards | 100 cards | `verified` remote `/api/stories?section=today&limit=100` before/after deployment |
| Generic Chinese titles | 65 | 63 | `verified` fixed sample replay; a later rolling sample was 64 |
| Observed Antonelli difficulty cards | 2 generic cards | 2 specific cards | `verified` Portuguese and Italian rows now render `基米·安东内利将2025赛季困难转化为2026年争冠动力`; English variant passes the same replay |
| API median latency (Today / Latest / Developing) | 476.580 / 469.531 / 476.911 ms | 488.29 / 488.09 / 492.65 ms | `verified` six sequential remote localhost requests after restart; small scheduler-contended increase, no material regression established |
| Stored Contents / Stories | 3,568 / 2,571 | 3,582 / 2,581 | `verified` remote read-only counts; scheduler observed new evidence, no migration or manual backfill |
| Claims / Story-content / Story-event links | 2,657 / 2,657 / 51 | 2,669 / 2,669 / 53 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate Story-content links / orphan Stories / orphan Story-content links |
| Test status | — | 87 local + 71 remote; compileall and mobile typecheck passed | `verified` |

The branch is intentionally limited to the measured driver/year/difficulty combination; no live AI tokens or extra source requests were used.

## Pirelli/Alonso safety headline coverage — iteration 032

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Fixed Today sample generic Chinese titles | 64 / 100 | 62 / 100 | `verified` replay of `/tmp/f1-today-032.json` through the display boundary |
| Observed Pirelli/Alonso safety cards | 2 generic | 2 concrete | `verified` both IDs in the fixed replay render the same factual safety headline |
| Remote API median latency (Today / Latest / Developing) | 522.13 / 493.67 / 482.65 ms | 473.76 / 472.20 / 472.47 ms | `verified` six sequential localhost requests per section; scheduler-contended sample |
| Stored Contents / Stories | 3,582 / 2,581 | 3,582 / 2,581 | `verified` remote read-only counts; no historical write or migration |
| Claims / Story-content / Story-event links | 2,669 / 2,669 / 53 | 2,669 / 2,669 / 53 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate links / orphan Stories / orphan Story-content links |
| Enabled RSS source health | 29 / 30 healthy | 24 / 30 healthy | `verified` post-deploy source snapshot; six transient/error rows, ESPN empty-feed persists |
| Twikit primary | healthy, 466 observed / 1 new / 465 duplicate | degraded after 1 timeout, no fallback | `verified` final `/api/health`; full List freshness remains `timeline_unverified` |
| Test status | 87 local + 71 remote | 87 local + 71 remote; compileall and typecheck passed | `verified` code and remote verification |

The headline result is a fixed-snapshot template-rate improvement, not a global accuracy or readability score. Source and Twikit health were observed only; no cadence or fallback change was attempted.

Final source-health recheck after the six-request/API window: `verified` 13/30 enabled RSS sources were healthy and 17 reported TLS/URL timeout or the existing ESPN empty-feed error; the health-check severity was degraded. This transient upstream snapshot is recorded for monitoring and was not attributed to the headline change.

## Audi momentum headline coverage — iteration 033

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Fixed Today sample generic Chinese titles | 62 / 100 | 60 / 100 | `verified` replay of `/tmp/f1-today-033.json` through the display boundary |
| Observed Audi cards | 2 generic | 2 concrete | `verified` both Story IDs render `奥迪连续四场得分后为近期F1势头降温` after deployment |
| Remote API median latency (Today / Latest / Developing) | 473.76 / 472.20 / 472.47 ms | 482.62 / 479.12 / 475.18 ms | `verified` six sequential localhost requests per section; scheduler-contended sample |
| Stored Contents / Stories | 3,583 / 2,582 | 3,594 / 2,593 | `verified` remote read-only counts; scheduler added evidence during the window |
| Claims / Story-content / Story-event links | 2,670 / 2,670 / 53 | 2,681 / 2,681 / 53 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate links / orphan Stories / orphan Story-content links |
| Enabled RSS source health | 17 / 30 healthy | 22 / 30 healthy | `verified` final source snapshot; ESPN empty feed and transient timeout rows remain |
| Twikit primary | healthy, 92 observed / 0 new / 92 duplicate | healthy, 93 observed / 0 new / 93 duplicate | `verified` final `/api/health`; zero fallback, `timeline_unverified` freshness |
| Test status | 87 local + 71 remote | 87 local + 71 remote; compileall and typecheck passed | `verified` code and remote verification |

Latency and source-count changes are observational only; the accepted experiment is limited to the fixed Audi title family.

Final post-report recheck: `verified` service remained active, Twikit was healthy at 186 observed / 0 new / 186 duplicate tweets after two direct reads with zero fallback, enabled RSS health was 29/30, and the database had 3,597 Contents, 2,596 Stories, 2,684 Claims, 2,684 Story-content links, and 53 Story-event links. Integrity remained 0 duplicate links / 0 orphan Stories / 0 orphan Story-content links.

## Ralf Schumacher jet-ski accident headline coverage — iteration 034

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Fixed Today sample generic Chinese titles | 61 / 100 | 60 / 100 | `verified` same `/tmp/f1-today-035.json` replay through the display boundary |
| Observed Ralf Schumacher BREAKING card | 1 generic | 1 concrete | `verified` Story `story_1cb99f3ba6da` renders `拉尔夫·舒马赫遭遇喷气式摩托艇事故`; linked evidence includes two sources and one `AVAILABLE` fulltext row |
| Remote API median latency (Today / Latest / Developing) | 482.79 / 482.46 / 483.00 ms | 488.98 / 484.26 / 483.41 ms | `verified` six sequential localhost requests per section; scheduler-contended, no material regression established |
| Stored Contents / Stories | 3,600 / 2,598 | 3,601 / 2,599 | `verified` remote read-only counts; scheduler added one Content and one Story during the window |
| Claims / Story-content / Story-event links | 2,686 / 2,686 / 53 | 2,687 / 2,687 / 53 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate links / orphan Stories / orphan Story-content links |
| Enabled RSS source health | 29 / 30 healthy | 29 / 30 healthy | `verified` ESPN remains the sole enabled empty-feed error |
| Twikit primary | healthy, 461 observed / 5 new / 456 duplicate | healthy, 91 observed / 0 new / 91 duplicate | `verified` post-deploy `/api/health`; zero fallback, one direct 91-item read, `timeline_unverified` |
| Test status | 87 local + 71 remote | 87 local + 71 remote; compileall and typecheck passed | `verified` |

The accepted change is limited to one observed headline family; no provider call, source request, schema change, historical write, or data merge was made.

Final post-report recheck: `verified` service remained active/enabled; Twikit was healthy at 367 observed / 2 new / 365 duplicate tweets with zero fallback, four direct reads and 93 items in the latest read; 29/30 enabled RSS sources were healthy with ESPN as the sole empty-feed error. Database counts were 3,603 Contents, 2,599 Stories, 2,687 Claims, 2,687 Story-content links, and 53 Story-event links; integrity remained 0 duplicate links / 0 orphan Stories / 0 orphan Story-content links / 0 relevant-unlinked Content.

## Italian Grand Prix schedule headline coverage — iteration 035

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Fixed Today sample generic Chinese titles | 59 / 100 | 58 / 100 | `verified` same `/tmp/f1-today-035b.json` replay through the display boundary |
| Observed Italian GP schedule card | 1 generic | 1 concrete | `verified` Story `story_0cc77f9e1c40` renders `2026年F1意大利大奖赛蒙扎赛程一览`; two linked sources have `AVAILABLE` fulltext |
| Remote API median latency (Today / Latest / Developing) | 488.26 / 486.22 / 486.73 ms | 487.65 / 486.56 / 486.78 ms | `verified` six sequential localhost requests per section; scheduler-contended, no material regression established |
| Stored Contents / Stories | 3,605 / 2,600 | 3,609 / 2,603 | `verified` remote read-only counts; scheduler added four Contents and three Stories during the window |
| Claims / Story-content / Story-event links | 2,688 / 2,688 / 53 | 2,692 / 2,692 / 55 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 | 0 / 0 / 0 | `verified` duplicate links / orphan Stories / orphan Story-content links |
| Enabled RSS source health | 29 / 30 healthy | 29 / 30 healthy | `verified` ESPN remains the sole enabled empty-feed error |
| Twikit primary | healthy, 461 observed / 4 new / 457 duplicate | healthy, 184 observed / 1 new / 183 duplicate | `verified` final `/api/health`; zero fallback, two direct 92-item reads, `timeline_unverified` |
| Test status | 87 local + 71 remote | 87 local + 71 remote; compileall and typecheck passed | `verified` |

The accepted change is limited to one observed schedule headline family; no provider call, source request, schema change, historical write, or data merge was made.

Final post-report recheck: `verified` service remained active/enabled; Twikit was healthy at 184 observed / 1 new / 183 duplicate tweets with zero fallback and `timeline_unverified` freshness; 29/30 enabled RSS sources were healthy. Database counts were 3,609 Contents, 2,603 Stories, 2,692 Claims, 2,692 Story-content links, and 55 Story-event links; integrity remained clean.

## Red Bull chemistry headline coverage — iteration 036

| Metric | Baseline | After | Evidence |
| --- | ---: | ---: | --- |
| Fixed Today sample generic Chinese titles | 59 / 100 | 58 / 100 | `verified` same `/tmp/f1-today-036.json` replay through the display boundary |
| Observed Red Bull chemistry card | 1 generic | 1 concrete | `verified` Story `story_45009b062c2f` renders `梅基斯与维斯塔潘默契良好，红牛持续重建`; two linked rows have `AVAILABLE` fulltext |
| Remote API median latency (Today / Latest / Developing) | not collected before deploy | 494.31 / 489.38 / 484.49 ms | `verified` six sequential localhost requests per section after deploy; scheduler-contended, not a code-level improvement claim |
| Stored Contents / Stories | 3,611 / 2,603 | 3,612 / 2,603 | `verified` remote read-only counts; scheduler added one Content and no Story during the window |
| Claims / Story-content / Story-event links | 2,692 / 2,692 / 55 | 2,692 / 2,692 / 55 | `verified` remote read-only counts |
| Database integrity | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | `verified` duplicate links / orphan Stories / orphan links / relevant-unlinked Content |
| Enabled RSS source health | 29 / 30 healthy | 29 / 30 healthy | `verified` ESPN remains the sole enabled empty-feed error |
| Twikit primary | healthy, 368 observed / 3 new / 365 duplicate | healthy, 92 observed / 0 new / 92 duplicate | `verified` final `/api/health`; zero fallback, one direct 92-item read, `timeline_unverified` freshness |
| Test status | 87 local + 71 remote | 87 local + 71 remote; compileall, mobile typecheck, and DOM smoke passed | `verified` code and remote verification |

The headline result is a fixed-snapshot template-rate improvement, not a global accuracy or readability score. Source and Twikit health were observed only; no cadence or fallback change was attempted.

Final post-report recheck: `verified` service remained active/enabled with Twikit healthy, 29/30 enabled RSS sources healthy, and database integrity unchanged. Full List freshness remains `timeline_unverified`.

Final stopped-round runtime snapshot: `verified` `/api/health` remained `ok`; Twikit primary was healthy at 644 observed / 3 new / 641 duplicate tweets, seven direct 92-item reads, zero fallback, and `timeline_unverified` freshness. Enabled RSS health was 29/30 with `espn-f1` the sole empty-feed error. The rolling Today 100 contained 57 generic titles and the target Story still rendered `梅基斯与维斯塔潘默契良好，红牛持续重建`. Database counts were 3,618 Contents, 2,607 Stories, 2,696 Claims, 2,696 Story-content links, and 55 Story-event links; duplicate links, orphan Stories/links, and relevant-unlinked Content remained 0/0/0/0. These are observational scheduler-window counts, not a new benchmark.

Final handoff check after the documentation commit: `verified` `/api/health` was still `ok`; Twikit was healthy at 735 observed / 5 new / 730 duplicate tweets, eight direct reads with 91 items in the latest read, zero fallback, and `timeline_unverified` freshness. Enabled RSS health remained 29/30 with `espn-f1` as the sole error; Today 100 remained 57 generic and the target concrete title unchanged. Database counts were 3,622 Contents, 2,610 Stories, 2,699 Claims, 2,699 Story-content links, and 55 Story-event links; integrity stayed 0/0/0/0. This is a runtime handoff observation, not a new experiment benchmark.
