# Experiments

## 001 — Twikit private List compatibility

- **Decision:** ACCEPTED
- **Problem:** Twikit 2.3.3's `ListLatestTweetsTimeline` request returned HTTP 404 even though authenticated List metadata and members were readable.
- **Evidence:** the owner-facing X List page issued a failed timeline request; the server reproduced the GraphQL 404. `ListMembers` succeeded. A direct account timeline request was rate-limited after repeated GraphQL calls.
- **Hypothesis:** use the working authenticated List-members endpoint as selection evidence, then rotate a single member timeline between polls; this preserves the primary Twikit path without immediately falling back to Agent-Reach.
- **Change:** cache List members for 30 minutes; after the failed legacy endpoint, rotate one member's `UserTweets` request. Do not bypass rate limits.
- **Validation:** `verified` 39 local tests passed; `verified` 40 deployed-server tests passed; `verified` deployed primary path received 38 tweets, 1 new, with no fallback.
- **Ceiling / side effect:** `unverified` end-to-end freshness across the full List. One account per 120-second poll trades coverage for rate-limit safety; retain only while monitored.
- **Commit:** `83f5e0d fix(x-reader): recover List ingestion after obsolete timeline endpoint`

## 002 — Local Expo Web CORS compatibility

- **Decision:** ACCEPTED
- **Problem:** the live Expo Web feed on `localhost:18081` showed `Failed to fetch` while the tunneled API returned HTTP 200.
- **Evidence:** the API emitted no `Access-Control-Allow-Origin` for that origin because it only allowed port 8081.
- **Hypothesis:** allow loopback browser origins on arbitrary ports, while continuing to reject non-local origins.
- **Change:** replace two fixed local origins with a loopback-only origin regex and add positive/negative CORS regression checks.
- **Validation:** `verified` target tests passed; `verified` server full suite passed; `verified` desktop and mobile Web screens loaded live data with no console errors.
- **Commit:** `0e485ee fix(api): allow local Expo web dev origins`

## 003 — Confirmed Story display preservation

- **Decision:** ACCEPTED
- **Problem:** a Story with a Formula1.com/X official confirmation was overwritten as “not officially confirmed” by a later non-official update.
- **Evidence:** the stored claim was `CONFIRMED`, but the displayed Story summary, body, and status regressed; 3 production Stories matched the same predicate.
- **Hypothesis:** confirmed display facts and official source status must not regress on an unconfirmed update, except when a denial or contradiction arrives.
- **Change:** preserve the display after a stored confirmed claim, retain `OFFICIAL` when any linked source is official, and apply a scoped numbered data migration to the 3 existing matches.
- **Validation:** `verified` new regression failed before the change and passed after; local and server suites each passed 42 tests; migration `008` reduced mismatches from 3 to 0; live desktop/mobile UI showed the corrected official status.
- **Side effect:** generic heuristic headlines and potential duplicate Story clusters remain separate pending a labeled benchmark.
- **Commit:** `c37f4c3 fix(story): preserve confirmed display across updates`

## 004 — Heuristic full-text paragraph de-duplication

- **Decision:** ACCEPTED
- **Problem:** heuristic FULLTEXT bodies repeated entire source-derived paragraphs, reducing readability without adding evidence.
- **Evidence:** 1,926 of 1,930 heuristic FULLTEXT Stories contained 3,710 exact duplicate paragraphs. A read-only production reproduction showed the local outline writing the same fact in both fallback “known” and uncertainty sections, plus a redundant “why it matters” section.
- **Hypothesis:** local outlines must place each fact in only its certainty-appropriate section; the shared body-writing boundary should drop exact duplicates defensively.
- **Change:** remove the local outline's fact-repeating pseudo-analysis, omit an empty confirmed section, and preserve only the first exact cleaned paragraph while persisting a body.
- **Validation:** `verified` 43 local tests and compile check passed; `verified` deployed-server suite passed (42 existing server tests); the same live Story regenerated from 2 duplicate paragraphs to 1; a backup-backed cleanup changed 1,926 bodies and reduced exact duplicates to 0; the live API returned one non-duplicate paragraph.
- **Side effect:** the heuristic path now favors concise factual coverage over fabricated “why it matters” analysis. Live-model output is unchanged except for exact-persistence de-duplication.
- **Commit:** `f9e1bb7 fix(editorial): remove repeated heuristic paragraphs`

## 005 — Non-F1 series relevance boundary

- **Decision:** ACCEPTED
- **Problem:** pure MotoGP, IndyCar, NASCAR, Formula E, ETRC, and similar series coverage entered the F1 feed when a multi-series publisher's body or footer mentioned F1.
- **Evidence:** real production Stories included direct MotoGP, IndyCar, NASCAR, and ETRC race coverage. A read-only replay of 2,264 currently relevant Content rows found 29 that the old rule accepted and the new rule rejects.
- **Hypothesis:** an explicit non-F1 series in the title should reject the item unless the title has an F1 anchor or a recognized F1 driver/team/circuit entity.
- **Change:** extend the existing rally-only exclusion to bounded series markers, use token boundaries to avoid substring mistakes, and add Isack Hadjar to the observed driver aliases so his F1 crossover item remains eligible.
- **Validation:** `verified` three boundary regressions, 45 local tests, and local compile passed; `verified` deployed-server suite passed (42 existing server tests); production-service checks reject a pure MotoGP item and retain Hadjar's crossover report.
- **Side effect:** this applies only to future intake. Existing Story evidence is retained rather than destructively removed; monitor new-content rejection samples for false negatives.
- **Commit:** `5c1a84d fix(relevance): reject non-F1 series coverage`

## 006 — Generic-title source evidence on Story cards

- **Decision:** ACCEPTED
- **Problem:** the production API's latest 50 cards included 45 generic heuristic Chinese titles, each followed by a dek repeating the same template; the broader snapshot had 1,820 generic titles among 2,190 Stories.
- **Evidence:** the real-source presentation benchmark records the API sample and the client DOM/screenshot. The stored `title_en` was non-empty for every sampled generic card, but titles span English, Portuguese, and X copy.
- **Hypothesis:** replacing only the repeated dek with the already-returned source headline makes generic cards distinguishable without inventing a multilingual Chinese translation.
- **Change:** cards whose Chinese title ends in the two measured generic templates now label and show `title_en` as `原始标题`; every other card keeps the existing dek.
- **Validation:** `verified` `npm run typecheck` passed. `verified` Browser QA against the real tunneled API passed on desktop and 390px: the source title appeared, the generic dek did not repeat, and a generic card still opened its Story detail. The only console warning is a stale Metro reconnect notice caused by restarting the local preview; no app error was observed.
- **Ceiling / side effect:** this is an evidence-preserving reading aid, not Chinese headline generation. It leaves stored generic titles untouched and may show a foreign-language or social-post source headline. A bounded, budgeted live-provider benchmark is needed before changing title-generation policy.

## 007 — Exact-title cross-source evidence attachment

- **Decision:** ACCEPTED
- **Problem:** the production database had 51 exact-title groups spanning two sources and two separate Stories (102 Content rows). One direct example was the same Liam Lawson / Red Bull report from RacingNews365 and GPToday.
- **Evidence:** the old regression created two Stories for that exact title. A read-only production query found 43 of the 51 groups satisfy the intended guard: five or more effective title tokens, a shared extracted entity, and no broad-roundup marker.
- **Hypothesis:** an exact, specific title plus shared entity is stronger evidence than the missing topic marker currently required by the matcher; it can attach future syndicated/reposted evidence without relaxing near-title matching.
- **Change:** classify that narrow condition as `SAME_STORY` before generic topic logic. Keep `roundup`, `round-up`, `Q&A`, and live-blog titles non-mutating.
- **Validation:** `verified` the new positive regression failed before the change and passed after; a matching exact-roundup regression stays `RELATED_STORY`; local suite passed 47 tests and compile passed. `verified` the deployed classifier returns `SAME_STORY` at confidence 1.0 for the real Liam Lawson pair. The 38/51 current-display replay result is a lower bound, not an historic merge claim.
- **Side effect:** no historical records were merged or deleted. Future event coverage still requires a larger human-labelled multi-language clustering benchmark before altering fuzzy thresholds.
- **Commit:** `87c6618 fix(dedupe): attach exact specific source titles`

## 008 — Read-only health and de-duplication probes

- **Decision:** ACCEPTED
- **Problem:** source-health and exact-title observations were one-off shell queries; there was no repeatable, non-mutating check for X fallback/rotation risk or for replaying historically split exact-title groups.
- **Evidence:** the production snapshot contained 51 exact-title groups split across Stories; the local snapshot contained 23 groups / 46 rows. The live API also returned HTTP 503 when unavailable, and the first probe surfaced an unhandled traceback instead of a health result.
- **Hypothesis:** small offline probes can make these observations repeatable and safe to run from a timer, while an unreachable API must produce an explicit unhealthy result.
- **Change:** add a read-only SQLite exact-title replay (`backend.dedupe_benchmark`) and a health assessor (`backend.health_check`) that can merge `/api/health`, report full-List freshness, and return exit code 2 when the API is unreachable. No production data or network source is modified by either probe.
- **Validation:** `verified` 22 targeted tests, `verified` full suite 61 tests, and `verified` `python3 -m compileall backend`; the local replay measured 23 groups / 46 rows, 15 guard-eligible, with all eligible pairs returning `SAME_STORY`.
- **Ceiling / side effect:** the probes do not prove live-provider quality or full-List freshness by themselves; the database replay is a narrow snapshot, and the API check requires `--api` for in-process X state.

## 009 — Full-List rotation freshness instrumentation

- **Decision:** ACCEPTED, monitor
- **Problem:** the deployed Twikit workaround restored primary List ingestion but could not show how stale the slowest member was across the complete private List.
- **Evidence:** the production reader was healthy with no Agent-Reach fallback, while full-List freshness remained `unverified`; the configured List has 80 authenticated members and the legacy timeline endpoint still returns HTTP 404.
- **Hypothesis:** tracking successful member reads, rotation progress, completed rotations, and the conservative age of unread members in the existing `/api/health` payload will make the ceiling measurable without increasing request count or changing source priority.
- **Change:** add in-memory rotation counters to `TwikitXReader.list_status()`, expose them through `XReaderRouter.status()`, and count only successful member reads. Unread members contribute their wait since rotation start, preventing freshness under-reporting.
- **Validation:** `verified` 23 targeted tests, `verified` full suite 63 tests, and `verified` compile check passed. `verified` deployment remained active; the first live snapshot reported 80 members, 0/80 reads, 0 full rotations, primary healthy, and 0 fallback. The full rotation remains intentionally unverified and no request cadence was changed.
- **Ceiling / side effect:** counters are process-local and reset on service restart; they are monitoring evidence, not historical freshness. A full 80-member pass requires continued observation at the existing 120-second source interval.

## 010 — Residual Indy visibility boundary

- **Decision:** ACCEPTED, monitor
- **Problem:** pure IndyCar content still appeared in the user-facing feed even after the broader non-F1 intake boundary had shipped.
- **Evidence:** `verified` the real 390px Web feed showed 2 standalone Indy titles in the pre-change today top 30. A read-only local database query found 5 historic Stories whose linked content titles were all explicit non-F1 markers (2 Indy, 3 MotoGP); their old `relevant=1` flags were retained from the pre-boundary heuristic.
- **Hypothesis:** recognizing standalone `Indy` and applying the same conservative title/entity rule at the read boundary will remove stale pure-series cards while preserving F1 crossover evidence.
- **Change:** add `Indy` to `NON_F1_SERIES`, extract the shared `is_explicit_non_f1_only` helper, and filter only Stories for which every linked title is explicitly non-F1 and has no F1 anchor or recognized entity. No historical rows or evidence were deleted or rewritten.
- **Validation:** `verified` 66 local tests and compile check passed, plus 48 tests in the deployed environment; `verified` local API today top-30 standalone Indy count changed 2 → 0; `verified` 390px Browser DOM/screenshot had no Indy/MotoGP cards and no console errors; `verified` remote service restarted successfully and remote today top-30 Indy/MotoGP count is 0. The F1-crossover guard remains covered by regression tests.
- **Ceiling / side effect:** the guard is intentionally conservative and does not classify `Euro RX`; one such card remains visible for observation. A deployment path mistake briefly caused a remote restart loop before the correct `backend/ai/` sync restored service; no data loss was observed.
- **Commit:** `6fee3de fix(relevance): hide residual Indy stories`

## 011 — Euro RX visibility boundary

- **Decision:** ACCEPTED, monitor
- **Problem:** one pure Euro RX Story remained in the user-facing top feed after the standalone Indy/MotoGP boundary was shipped.
- **Evidence:** `verified` the remote today API returned 1 Euro RX title in its first 30 results; a read-only local replay found 3 historic Stories whose linked titles were Euro RX variants and had been retained by the old relevance heuristic.
- **Hypothesis:** adding only the observed `Euro RX`, `Euro RX1`, and `Euro-RX` title markers to the existing conservative boundary will hide those stale pure-series rows without affecting F1 crossover evidence.
- **Change:** extend `NON_F1_SERIES` with the three observed Euro RX spellings. The existing intake and all-linked-content read guard then reject future and historic pure Euro RX rows; no database evidence is deleted or rewritten.
- **Validation:** `verified` 67 local tests and compile check passed; `verified` 49 tests in the deployed environment passed; `verified` local and remote today top-30 Euro RX count changed 1 → 0; `verified` 390px Browser DOM/screenshot contained no Euro RX, Indy, or MotoGP cards and no console errors; `verified` remote Twikit service restarted healthy with zero fallback.
- **Ceiling:** other unlisted racing-series names remain unclassified; collect another labelled sample before expanding this list.
- **Commit:** `d04d738 fix(relevance): filter residual Euro RX stories`

## 012 — ESPN failure-source backoff

- **Decision:** ACCEPTED, monitor
- **Problem:** ESPN was repeatedly failing without producing content, adding avoidable scheduler work and upstream requests.
- **Evidence:** `verified` the two-hour remote journal window contained repeated `espn-f1` failures (empty parsed feed `ValueError` and HTTP 403) and the live source row had no `last_success_at`; the source was still configured for 600 seconds.
- **Hypothesis:** a bounded 3600-second interval will reduce invalid attempts 6x while keeping the source enabled for later recovery.
- **Change:** change only `espn-f1.fetch_interval_seconds` from 600 to 3600; startup seeding persists the value to the existing source row. No source disable, parser change, or database deletion.
- **Validation:** `verified` 68 local tests, `verified` 50 deployed-server tests, and `verified` compile check passed. The service is active/enabled; the remote row persisted interval 3600; `/api/health` remained OK; the latest Twikit snapshot was primary healthy with zero fallback. No new ESPN retry appeared in the four-minute post-restart observation window.
- **Metric expectation:** failed ESPN attempts per two hours 12 observed → at most 2 under a stable 3600-second cadence; this longer-window reduction is not yet fully measured.
- **Ceiling / side effect:** ESPN coverage remains unavailable; one-hour backoff can delay recovery if the feed returns. Reassess after a longer observation window or a lawful replacement benchmark.
- **Commit:** `1fc6547 fix(sources): slow repeated ESPN failures`

## 013 — Interrupted enrichment recovery

- **Decision:** ACCEPTED, monitor
- **Problem:** one real F1LATAM Content was present in production with `relevant=NULL`, `enrichment_json={}`, and no Story relation, so a write interruption had permanently removed it from the user-facing pipeline.
- **Evidence:** `verified` production query found exactly 1 such row; its Spanish F1 title and body were independently re-enriched as `is_f1_relevant=true` with Norris, Hamilton, and Antonelli entities. The other 872 unlinked rows were explicitly `relevant=0` and are expected non-F1 evidence.
- **Hypothesis:** a bounded retry for only `relevant IS NULL AND enrichment_json='{}'` rows can complete the missing deterministic stage without fetching again or spending live-model tokens.
- **Change:** recover at most 20 rows per pass, use stored fulltext/raw fields through the `RawContent` boundary, apply deterministic enrichment, attach relevant rows to Story, and keep a process-local attempted set to avoid retry loops.
- **Validation:** `verified` 1 targeted and 69 local tests before deployment; `verified` 1 targeted and 51 deployed-server tests plus compile check. The real row changed to `relevant=1`, structured enrichment, one Story link, and its Story body was generated; pending un-enriched rows changed 1 → 0 and relevant unlinked Content is 0. Service active/enabled, `/api/health` OK, and Twikit primary healthy with fallback=0.
- **Metric:** recoverable pending F1 Content 1 → 0; relevant unlinked Content 1 → 0. No historical non-F1 evidence was changed.
- **Ceiling / side effect:** failures that recur after a process restart can be retried once per process; a larger persistent retry ledger would require schema/operations evidence. Recovery is intentionally heuristic to avoid an unbounded AI call.
- **Commit:** `ab5cf94 fix(ingestion): recover interrupted enrichment`

## 014 — Strong non-F1 context boundary

- **Decision:** ACCEPTED, monitor
- **Problem:** the remote Latest 50 still exposed three clearly non-F1 items: two Milwaukee Mile/Indy race reports and one consumer-vehicle price article. Their body/entity aliases (`McLaren`, `Honda`) had allowed historical Stories to survive the existing title-only series guard.
- **Evidence:** `verified` the pre-change remote API sample contained 3 marker cards: `Milwaukee Mile` (two titles), `Toyota RAV4/Honda Civic/Super Duty` (one title). Production counts were 3,494 Contents and 2,540 Stories; no data mutation was needed.
- **Hypothesis:** four narrow, strong context markers can be treated as non-F1 unless the title explicitly anchors Formula 1; the guard should override incidental team aliases while preserving F1 crossover titles.
- **Change:** add `Milwaukee Mile`, `RAV4`, `Civic`, and `Super Duty` to the existing shared `is_explicit_non_f1_only` boundary. This affects future intake and the conservative API read filter; it does not delete or rewrite stored evidence.
- **Validation:** `verified` 20 focused tests, 70 local tests, local compile, diff check, 52 deployed tests, and remote compile passed. The post-deploy remote Latest 50 contained 0 marker cards (3 → 0), while a Honda/F1 positive regression stayed eligible. Service active/enabled; Twikit primary healthy with fallback 0.
- **Metric:** marker-card exposure in the sampled Latest 50 decreased 3 → 0; database counts stayed unchanged.
- **Ceiling / side effect:** marker coverage is intentionally narrow and multilingual false-negative rate is unmeasured. Do not expand the list without another labelled production sample.
- **Commit:** `54eb333 fix(relevance): reject observed non-F1 feed context`

## 015 — Observed headline alias and predicate coverage

- **Decision:** ACCEPTED, monitor
- **Problem:** the remote Latest 50 still contained 38 generic Chinese titles (`相关报道出现新进展` or `合同谈判出现新进展`), so distinct source headlines collapsed into the same user-facing label.
- **Evidence:** `verified` a remote API sample at 2026-08-31T02:49Z showed 38/50 stored generic titles. The same sample included untranslated Ralf Schumacher, Liam Lawson, Jack Doohan, and headline predicates such as `injured`, `accident`, `names`, `why`, `discusses`, `plans`, and `affect`.
- **Hypothesis:** adding only the observed driver aliases and narrow English headline predicates to the existing deterministic translator will reduce generic fallbacks for future intake without changing source selection, Story matching, or AI spend.
- **Change:** add aliases for Ralf Schumacher, Liam Lawson, and Jack Doohan; route `accident`/`injured` to the existing accident title; route `names`/`why`/`discusses`/`plans`/`affect` to the existing response title. No historical rows were rewritten.
- **Validation:** `verified` 3 focused regressions, 71 local tests, compileall, and `npm run typecheck` passed. `verified` deployed `tests/test_core.py` (20 tests) and compileall passed; service active/enabled. Replaying the same 50 remote `title_en` values through the deployed code reduced generic output 38 → 32 (50 → 32); this is a deterministic replay, not a claim that stored Stories changed.
- **Metric / ceiling:** generic-title fallback rate in the fixed sample decreased 76% → 64%. The Chinese response title remains intentionally broad, and live-provider quality, semantic accuracy, and historical reprocessing remain unverified.
- **Commit:** `806dae8 fix(heuristic): cover observed headline verbs`

## 016 — Use deterministic draft text for MIXED-coverage bodies

- **Decision:** REJECTED
- **Problem:** the real remote database contained 10 `MIXED`-coverage Stories whose persisted bodies all began with the generic summary; the live Web detail for the Ralf Schumacher Story showed the same fallback despite one linked source having `AVAILABLE` full text.
- **Evidence:** `verified` production query at 2026-08-31T02:59Z: 10/10 mixed bodies were summary-like. `verified` Browser detail showed a generic body and a source preview containing substantially more evidence.
- **Hypothesis:** use the existing heuristic editorial draft when any linked source has available full text, then retain the mixed-coverage caveat.
- **Experiment:** read-only replay selected only `AVAILABLE` source rows for the existing draft builder and appended the current caveat; no schema, code, or production data changed.
- **Result:** `verified` candidate text was longer in all 10 cases, but it retained raw English/feed boilerplate and one contaminated excerpt included unrelated MotoGP text. Character count improved while readability and source precision regressed.
- **Decision rationale:** reject and keep the conservative summary fallback. A future body fix needs safer fact extraction and a labelled benchmark; no paid-model call was made.

## 017 — NewsOnF1 timeout backoff

- **Decision:** ACCEPTED, monitor
- **Problem:** the enabled NewsOnF1 feed blocked the scheduler on a read timeout while yielding no usable entries; retrying at the prior 1200-second cadence spends network time without evidence of coverage.
- **Evidence:** `verified` the remote application-path `backend.sources.rss.fetch` probe timed out after 20.6 seconds, and direct feed probes were slow/empty. The source had a prior success at 02:38:33Z and a failure at 02:59:21Z, so one failure alone did not justify disabling it.
- **Hypothesis:** a 3600-second interval will reduce repeated invalid work while preserving a lawful recovery path; source health and coverage should remain visible.
- **Change:** changed only NewsOnF1's registry interval from 1200 to 3600 seconds. The source remains enabled; no schema or data mutation was made.
- **Validation:** `verified` focused scheduler tests (3 passed), full local suite (72 passed), compileall, diff check, deployed focused tests (3 passed), deployed compileall, active/enabled service, and persisted production interval. After restart, no new NewsOnF1 fetch was attempted in the short observation window; Twikit stayed primary healthy with 184 duplicate tweets, 0 new, and 0 fallback.
- **Metric:** `inferred` invalid-attempt ceiling over two hours falls from at most 6 to at most 2 (3× fewer opportunities). Long-run success/coverage and exact retry counts remain unmeasured.
- **Ceiling / side effect:** recovery can be delayed by up to one hour when the feed returns; do not disable or promote the source without a longer success/coverage sample.
- **Commit:** `d9bd053 fix(sources): back off unreachable NewsOnF1`

## 018 — Observed Japanese headline coverage

- **Decision:** ACCEPTED, monitor
- **Problem:** the real remote Latest 50 still had 38/50 generic Chinese titles; several Japanese F1 headlines contained identifiable drivers, teams, an event, and explicit signals but were reduced to a generic fallback.
- **Evidence:** `verified` the remote API sample at 2026-08-31T03:22Z contained five such Japanese headlines (Norris, Perez, Piastri, Mercedes, and a Ferrari/Italian GP engine update). The existing deterministic replay baseline was 32/50 generic after iteration 015.
- **Hypothesis:** adding only the observed Japanese aliases, the Japanese Italian-GP spelling, and three bounded signal groups will make those headlines more informative without provider calls or changing Story matching.
- **Change:** add non-ASCII driver matching, Japanese driver/team aliases, `イタリアGP`, and explicit title outputs for title contention, upgrades, and performance/future signals. No historical Story rows were rewritten.
- **Validation:** `verified` focused tests (21 passed), full local suite (73 passed), compileall, diff check, deployed focused tests (21 passed), deployed full suite (55 passed), deployed compileall, active/enabled service, and five real API latency samples. Replaying the same 50 remote titles after deployment produced 28/50 generic titles (32 → 28).
- **Metric:** `verified` fixed-sample generic fallback decreased 64% → 56% (4 additional titles), while the stored API sample remains 38/50 because historical data was preserved.
- **Ceiling / side effect:** this is a narrow observed-language patch; Japanese semantic coverage outside these signals and all other languages remain unmeasured. Do not expand aliases without another labelled sample.
- **Commit:** `56e9ed3 fix(heuristic): cover observed Japanese headlines`

## 019 — Direct List freshness state

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the live remote process accumulated 658 Twikit tweets while `/api/health` still returned `list_freshness={}`. This hid whether the direct List timeline was succeeding or the member-rotation measurement had never started.
- **Evidence:** `verified` the configured List source remained enabled at a 120-second interval, Twikit stayed healthy with no fallback, and a code-level replay showed that successful direct timeline parsing left `list_status()` empty.
- **Hypothesis:** report successful direct timeline reads explicitly as `timeline_unverified`; this makes the full-list coverage ceiling visible without adding requests or changing cadence.
- **Change:** record the last direct timeline success, read count, and parsed item count in `TwikitXReader.list_status()`. Teach `backend.health_check` to emit a degraded `ISSUE-002` finding for this mode.
- **Validation:** `verified` 75 local tests, compileall, and mobile typecheck passed. `verified` after deployment, `/api/health` reported `freshness_mode=timeline_unverified`, `timeline_reads=1`/`2`, `timeline_items_last_read=94`, healthy Twikit primary, and zero fallback. The service remained active/enabled and no request cadence or stored data changed.
- **Ceiling / side effect:** direct timeline success still does not prove that every List member is covered; the health result is intentionally degraded until a full member-rotation measurement exists. State remains process-local and resets on restart.
- **Commit:** `ee38bc7 fix(x-reader): expose direct List freshness gap`

## 019 follow-up — Spanish Grand Prix circuit alias boundary

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the live Spanish Grand Prix headline `Gran Premio de España` was incorrectly assigned the `Spa-Francorchamps` entity because the ASCII alias matcher accepted the substring `spa` inside `España`.
- **Evidence:** `verified` a fixed remote Latest-50 replay contained one false `spa-francorchamps` entity before the change; the same replay contained zero after deployment. The title remained F1-relevant.
- **Hypothesis:** apply the existing word-boundary matcher to ASCII team/circuit aliases while retaining substring matching for non-ASCII aliases.
- **Change:** bound ASCII aliases in `_find_entities`; add a regression test for the Spanish title. No Story, Content, or source data was rewritten.
- **Validation:** `verified` focused regression, full 76-test local suite, compileall, mobile typecheck, and deployed service restart passed; the fixed replay changed the false-entity count 1 → 0.
- **Ceiling:** this protects token-boundary false positives only; multilingual entity recall remains unmeasured.
- **Commit:** `ff012de fix(heuristic): bound ASCII circuit aliases`

## 020 — F1 Analysis rate-limit backoff

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` `f1-analysis` produced three HTTP failures in the preceding 24-hour journal window; the latest source row was HTTP 429 and the interval remained 1200 seconds.
- **Evidence:** `verified` failures occurred at 2026-08-30T19:11:22+08:00, 2026-08-31T09:20:53+08:00, and 2026-08-31T12:02:06+08:00. The source had a prior success, so disabling it would be premature; the current failure was rate limiting rather than an empty-feed parse alone.
- **Hypothesis:** a 3600-second interval will cut invalid-attempt opportunities by 3x while keeping the source enabled and preserving a lawful recovery path.
- **Change:** change only `f1-analysis.fetch_interval_seconds` from 1200 to 3600 and add a registry regression test.
- **Validation:** `verified` 4 focused scheduler tests, 77 local tests, compileall, mobile typecheck, 4 deployed scheduler tests, 57 deployed tests, and deployed compileall passed. The remote source row persisted 3600 seconds; no new `f1-analysis` failure appeared after restart during the observation window. Twikit stayed healthy primary with zero fallback; no schema or data mutation occurred.
- **Metric / ceiling:** `inferred` maximum invalid-attempt opportunities fall from 72/day to 24/day under a continuously due source. Long-run failure rate and coverage/recovery latency remain unmeasured; re-evaluate after at least 24 hours or a successful feed recovery.
- **Commit:** `ef1747d fix(sources): slow repeated F1 Analysis rate limits`

## 021 — Category-aware Today ranking

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` all 2,547 production Stories carried the schema default `importance_score=0.5`; Today therefore had no stored importance signal and its top 20 contained 16 generic-title cards.
- **Evidence:** `verified` the remote Today top 100 had one stored importance value, while the same API sample showed a freshness-led mix dominated by 11 BREAKING cards in its top 20. The database contained no duplicate links, orphan Stories, or relevant-unlinked Content.
- **Hypothesis:** derive a bounded category/status importance component at read time for default rows. This should move confirmed, official, technical, regulation, and multi-source Stories above routine breaking cards without a risky historical backfill.
- **Change:** add category weights and small status bonuses to `story_score`; preserve any explicitly stored non-default score. Add a regression that confirmed FIA outranks routine BREAKING when both are equally fresh.
- **Validation:** `verified` 23 focused and 78 local tests, compileall, mobile typecheck, 58 deployed tests, deployed compileall, active/enabled service, and real Web Today/Story-detail smoke all passed. In the fixed remote sample, generic Today top-20 cards fell 16 → 11, category mix shifted to DRIVER 11 / TECHNICAL 3 / FIA 3 / TEAM 2 / RACE_WEEKEND 1, and computed-score uniqueness rose 94 → 99. A transient initial copy to the remote repository root was removed before the correct module-path deployment; no service data changed.
- **Metric / ceiling:** `verified` stabilized Latest latency remained 429.31 ms median versus 429.16 ms baseline; database integrity stayed 0/0/0. This is a conservative read-time ranking signal, not a labelled 0–100 editorial judge; category heuristics and multilingual importance remain uncalibrated, and stored historical `importance_score` values are still 0.5.
- **Commit:** `075fad3 fix(ranking): restore category-aware Today ordering`

## 022 — Broadcaster brand no longer anchors non-F1 promotions

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the remote Latest 100 contained one clear IndyCar/Milwaukee promotional card from `@SkySportsF1`. The card was visible because the broadcaster's `Sky Sports F1` brand text satisfied the title-level F1 anchor even though the story itself was not F1 coverage.
- **Hypothesis:** stripping only the observed broadcaster brand spellings before checking for an F1 anchor will hide this non-F1 promotion while preserving actual F1 titles and F1 crossover reporting.
- **Change:** the shared `is_explicit_non_f1_only` helper now removes `SkySportsF1` and `Sky Sports F1` from anchor detection. No database, scheduler, source, or provider behavior changed.
- **Validation:** `verified` local focused tests (33 passed), full local suite (79 passed), compileall, mobile typecheck, deployed focused tests (24 passed), deployed full suite (59 passed), deployed compileall, active/enabled service, and post-restart health all passed. The same remote Latest 100 changed from 1 to 0 explicit IndyCar/Milwaukee/MotoGP/Formula E/NASCAR marker cards. Database integrity remained 0 duplicate links, 0 orphan Stories, and 0 relevant-unlinked Content.
- **Metric / ceiling:** `verified` one measured marker card was removed from the fixed Latest 100 sample; this is a narrow visibility/intake regression fix, not evidence of complete multilingual series detection. Full frontend visual smoke and broader non-F1 recall remain unverified.
- **Commit:** `a068cc0 fix(relevance): ignore broadcaster brand as F1 anchor`

## 023 — Deprioritize obvious social promotions in Today ranking

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the real remote Today top 30 placed an `@AUTOSPORT_web` magazine-promotion repost first; the fixed Today top 100 contained 10 obvious social/promotion markers, including collection, live-show, and merchandise language.
- **Evidence:** `verified` the same remote API sample had 1 obvious promotion in Today top 20 and 10 in Today top 100 before the change. Ordinary social news such as a driver contract post remained a desired candidate, so a broad account or `@` filter would be unsafe.
- **Hypothesis:** a small score deboost for only observed promotion phrases on `@`-prefixed titles will reduce homepage clutter while preserving ordinary social reporting.
- **Change:** `story_score` applies a 0.75 multiplier when `_is_obvious_social_promotion` matches; the marker list is intentionally narrow and labelled with a ponytail ceiling comment. No database, source, API, or frontend behavior changed.
- **Validation:** `verified` local focused/full tests (34/80), compileall, mobile typecheck, remote focused/full tests (25/60), remote compileall, active service, no-data-mutation checks, and real Expo Web Today/Story-detail DOM smoke all passed. The fixed remote Today sample changed obvious promotions 1 → 0 in top 20 and 10 → 1 in top 100; generic cards changed 10 → 9 and 75 → 72 respectively.
- **Metric / ceiling:** `verified` Latest remains freshness ordered and still shows one obvious promotion in its top 20; this is expected. `unverified` complete social-intent recall, multilingual coverage, and long-run engagement impact.
- **Commit:** `5d49c37 fix(ranking): deboost obvious social promotions`

## 024 — Hide source-language heuristic `FULLTEXT` bodies

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` a remote scan found 2,280 of 2,282 heuristic `FULLTEXT` Stories with at least 25% ASCII letters (median ratio 0.837; 2,219 at ≥50%). The real Story-detail page exposed the source-language claim text as the Chinese body.
- **Hypothesis:** non-live heuristic `FULLTEXT` drafts should use the existing conservative summary-plus-coverage fallback at both the write boundary and API display boundary; live provider drafts must remain untouched.
- **Change:** `_persist_story_body` now rejects source-language heuristic drafts using a bounded prefix ratio check. `body_for_display` short-circuits non-live `FULLTEXT` rows to `_limited_body`, and `_story_payload` applies it to list/detail responses. Historic rows are not rewritten. The initial full-body API scan was measured as slower, so the final path checks metadata before any body cleaning/scanning.
- **Validation:** `verified` local full tests (82), remote full tests (66), local/remote compileall, mobile typecheck, active service, Twikit primary health with zero fallback, remote API body check, real Expo Web Today/detail DOM smoke, and database integrity 0/0/0 all passed.
- **Result:** `verified` the first real Story detail now shows the conservative Chinese body and retains source previews/links. In a remote Today 100 sample, 77 non-live `FULLTEXT` items had 0 bodies at ≥25% or ≥50% ASCII after display; mixed-coverage fallbacks are intentionally outside this experiment. Final Today latency was 451.79 ms median versus 441.78 ms in iteration 023 (20-request sample; no material regression established).
- **Commits:** `d0a7990 fix(editorial): hide source-language heuristic bodies`; `3f1f145 perf(editorial): sample heuristic body prefix`; `e1a221e perf(editorial): avoid historical body scans`; `bbd9d76 perf(api): short-circuit safe body display`
- **Ceiling:** `unverified` richer Chinese synthesis, live-provider quality, and long-run latency distributions. Keep the conservative fallback until a bounded AI budget and labelled quality benchmark exist.

## 025 — Cover observed English headline phrases without broad API reparsing

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the real Today 100 sample still contained 76 generic Chinese titles (12 in top 20). The deployed deterministic writer already had enough evidence to make several English headlines specific, but historic API rows retained their stored generic titles.
- **Hypothesis:** four exact, observed phrase families (`turn up the heat`, `power and influence`, `set to honour`, `bad moments`) can safely produce specific Chinese titles; the API can apply them only to matching historic generic rows and align the lead without mutating storage.
- **Change:** added four phrase branches to `_translate_title`, `title_for_display`, and a summary-prefix alignment in `_story_payload`. A first broad display reparse was tested and rejected for latency; the final implementation gates reparsing before entity extraction to those four phrases only.
- **Validation:** `verified` local full tests (84), remote full tests (66), compileall, mobile typecheck, active service, healthy Twikit primary with zero fallback, remote API sample, database integrity 0/0/0, and real Expo Web Today/detail DOM smoke all passed.
- **Result:** `verified` the fixed Today sample improved generic titles 76 → 71 and top 20 12 → 7; a read-only replay of 3,534 production Content titles improved generic heuristic output 2,930 → 2,922. The first Story now has a specific Chinese title and matching lead. Final stabilized API medians were Today 463.22 ms and Latest 460.48 ms, close to the prior ~452/460 ms path.
- **Commits:** `fd7d82d fix(heuristic): cover observed English headline phrases`; `303bde6 fix(api): render specific historic fallback titles`; `fb5a976 fix(api): keep historic fallback summaries aligned`; `c3cb995 perf(api): bound historic title reparsing`
- **Ceiling:** `unverified` semantic accuracy for new translations, multilingual recall, long-run engagement, and complete List freshness. Keep the phrase list bounded until a labelled benchmark exists.

## 026 — Merge the observed article/social duplicate conservatively

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the real `power and influence` report existed as two Story rows: a RacingNews365 article and its `@Racingnews365c` social post. The current classifier returned `RELATED_STORY` at 0.542, so both appeared as separate homepage cards.
- **Hypothesis:** requiring the same distinctive phrase, at least two shared concrete entities, and 0.30 title-token overlap will merge this observed pair without broad fuzzy matching.
- **Change:** added one `OBSERVED_SHARED_PHRASES` guard in `classify()`; no schema, source, API, or stored-row change.
- **Validation:** `verified` local focused/full tests (35/86), remote full tests (70), compileall, mobile typecheck, active service, remote pair replay, temporary in-memory `attach_content()` replay, database integrity 0/0/0, and real Expo Web DOM smoke all passed.
- **Result:** `verified` the pair now classifies `SAME_STORY` at 0.99 and a read-only attach replay selects the existing Story. Historic duplicate cards remain because no risky historical merge was performed.
- **Commits:** `09a3bf4 fix(stories): merge observed social article pair`
- **Ceiling:** `unverified` broader multilingual/fuzzy clustering precision, recall, and long-run duplicate reduction. Keep the guard narrow until a labelled benchmark exists.

## 027 — Prevent false accident context in deterministic headlines

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the same 15 real production accident/injury titles exposed four deterministic errors: 8 invented the default `大奖赛` context, 2 treated `injured` alone as a crash, 1 matched `pit` inside `hospital` and produced a strategy headline, and 1 treated idiomatic `by accident` as a crash.
- **Hypothesis:** accident output should require explicit crash vocabulary and should never invent a race context or interpret an idiom as an incident; lexical strategy checks need word boundaries.
- **Change:** require `crash`/`accident`/related incident terms, exclude `by accident`, suppress event context for watercraft incidents, use `F1` when no driver/team is known, and match `pit` as a word.
- **Validation:** `verified` the fixed 15-row production replay reduced all four error counts to 0 while retaining the explicit Dutch GP crash output; local full tests (86), remote tests (70), compileall, mobile typecheck, service restart, API smoke, database integrity, and real Expo Web DOM Story-detail smoke all passed.
- **Result:** `verified` no source adapter, schema, API contract, historical row, or AI provider changed. Post-deploy Today/Latest medians were 475.41/471.53 ms in six-request samples; no material regression was established.
- **Commit:** `f638941 fix(heuristic): avoid invented race context for accidents`
- **Ceiling:** `unverified` broader multilingual incident semantics and generic-title coverage; keep this lexical guard narrow until a labelled headline benchmark exists.

## 028 — Clarify observed Verstappen silly-season headlines

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the remote Today 30-card sample contained 16 generic fallback titles, including two real Verstappen headlines repeating the same `马克斯·维斯塔潘相关报道出现新进展` card title. Both source headlines explicitly described a quiet driver-market period after a Verstappen deal.
- **Hypothesis:** a phrase gate requiring `silly season`, `verstappen`, and `deal` can produce a specific Chinese title without broad semantic translation or historical writes.
- **Change:** added one deterministic `_translate_title()` branch and included the same phrase in the existing display-only historic retranslation gate.
- **Validation:** `verified` local 86 tests, remote 70 tests, compileall, mobile typecheck, service restart, Twikit health, database integrity, six-request API latency samples, and real Expo Web Today/detail DOM smoke all passed.
- **Result:** `verified` the fixed remote sample changed generic display titles 16 → 14 (two cards now read `马克斯·维斯塔潘新合同或令车手市场趋于平静`); API latency stayed in the existing ~0.46–0.47 s range, and stored Stories/Content were not rewritten. No provider call or new source request was made.
- **Commit:** `9fa46b4 fix(heuristic): clarify Verstappen silly-season headlines`
- **Ceiling:** `unverified` broader generic-title coverage, semantic accuracy outside this exact phrase family, long-run engagement, live-provider quality, and complete List freshness.

## 029 — Clarify observed Norris contract headlines

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the remote Today 30-card sample had two real Norris/McLaren contract reports sharing the generic fallback `兰多·诺里斯合同谈判出现新进展`; the observed English titles contained the concrete phrases `'dead' F1 driver market` and `interest from elsewhere`.
- **Hypothesis:** two exact phrase gates can make these cards distinguishable while avoiding broad multilingual translation and historical writes.
- **Change:** added two deterministic `_translate_title()` branches and included the same two phrases in the existing display-only historic retranslation gate; no source, schema, API contract, or stored-row change.
- **Validation:** `verified` local focused/full tests (29/86), remote full tests (70), compileall, mobile typecheck, service restart, Twikit health, database integrity, six-request API latency samples, and real Expo Web Today/Story-detail DOM smoke all passed; browser error/warn logs were empty.
- **Result:** `verified` the fixed remote sample changed generic display titles 14 → 12. The two cards now render `兰多·诺里斯新合同折射F1车手市场趋于沉寂` and `兰多·诺里斯确认签署迈凯伦新合同前曾获其他车队兴趣`; API medians remained 471.492/470.923/466.325 ms for Today/Latest/Developing, and no provider call or extra source request was made.
- **Commit:** `65b6f50 fix(heuristic): clarify Norris contract headlines`
- **Ceiling:** `unverified` broader generic-title coverage, multilingual semantic accuracy, long-run engagement, live-provider quality, and complete List freshness. Keep the phrase gate bounded until a labelled benchmark exists.

## 030 — Merge the observed Lawson return pair conservatively

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` one Liam Lawson/Red Bull event existed as three historic Stories (GPToday, RacingNews365, and an X List post). The real RSS↔X pair shared `most challenging` and the same event, but the deployed classifier returned `RELATED_STORY/0.333` because the historic Story JSON lacked the later Lawson alias.
- **Hypothesis:** adding this exact observed phrase and recovering entities from the Story title only inside the guard will return `SAME_STORY` while retaining the two-entity and 0.30 title-overlap safety gates.
- **Change:** added `most challenging` to `OBSERVED_SHARED_PHRASES`; the guard unions stored Story entities with entities parsed from `story.title_en`. No schema, source, API, provider, or historical-row change.
- **Validation:** `verified` local focused/full tests (39/87), remote full tests (71), compileall, mobile typecheck, service restart, Twikit health, six directional real-row replays, and an in-memory attach replay with transaction rollback all passed. The attach replay selected existing `story_ecc56e9adb45` with `BACKGROUND` and created 0 new Stories.
- **Result:** `verified` all six directional pair replays now return `SAME_STORY` at 0.99–1.0. The production database still preserves the three historic rows, generic-title display count stayed 67/100, and API medians remained 476.580/469.531/476.911 ms for Today/Latest/Developing. No provider call or extra source request was made.
- **Commit:** `90c288a fix(stories): merge observed Lawson return pair`
- **Ceiling:** `unverified` broader fuzzy/multilingual clustering precision, recall, long-run duplicate reduction, live-provider quality, and complete List freshness. Keep this phrase-specific guard bounded until a labelled benchmark exists.

## 031 — Clarify multilingual Antonelli 2025-to-2026 headlines

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` a rolling real Today sample contained two generic Antonelli cards for the same 2025-difficulty/2026-championship theme; the English, Portuguese, and Italian source variants carried concrete years and difficulty wording.
- **Hypothesis:** a bounded driver + year pair + difficulty-signal predicate can produce one factual Chinese headline for this observed family without broad multilingual guessing.
- **Change:** added one deterministic `_translate_title()` branch and the identical predicate to the existing read-time display gate. No schema, source, API, prompt, provider, or budget change.
- **Validation:** `verified` local 87 tests, remote 71 tests, compileall, service restart, source/health checks, database integrity, API latency sampling, mobile typecheck, and real Expo Web Today/detail DOM smoke passed; browser error/warn logs were empty.
- **Result:** `verified` the fixed 100-card replay reduced generic titles 65 → 63; two observed live cards now display `基米·安东内利将2025赛季困难转化为2026年争冠动力`. A later rolling sample measured 64 generic cards, so this is a narrow phrase-rate result rather than a global quality claim.
- **Commit:** `6295062 fix(headlines): clarify Antonelli 2025 to 2026 story`
- **Ceiling:** `unverified` broader multilingual semantics, live-provider quality, and long-run readability. Keep the predicate narrow until a labelled headline benchmark exists.

## 032 — Clarify Pirelli/Alonso safety headlines

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` two identical cards in a fixed 100-story Today snapshot represented the same Pirelli/Fernando Alonso safety report but displayed the generic `费尔南多·阿隆索相关报道出现新进展` title.
- **Evidence:** `verified` the source headline was `Pirelli open to resuming key F1 safety talks after unusual Fernando Alonso failure`; both stored rows were independently replayed as `SAME_STORY/1.0`, so this experiment targets title clarity rather than historical merging.
- **Hypothesis:** a narrow Pirelli + Alonso + `safety talks` + `failure` predicate can expose the concrete event without broad translation or risky merges.
- **Change:** added one deterministic `_translate_title()` branch and the identical read-time display gate. No source, schema, API, prompt, provider, budget, or stored-row change.
- **Validation:** `verified` local 30 focused / 87 full tests, remote 71 tests, compileall, mobile typecheck, service restart, database integrity, six-request API sampling, and real Expo Web Today/detail DOM smoke passed; browser error/warn logs were empty.
- **Result:** `verified` the fixed 100-card replay changed generic display titles 64 → 62; both observed cards render `费尔南多·阿隆索异常故障后倍耐力准备重启F1安全讨论`. Remote API remained responsive; no source or AI request was added.
- **Commit:** `64e26dd fix(headlines): clarify Pirelli Alonso safety story`
- **Ceiling:** `unverified` broader multilingual semantics, global accuracy/readability, live-provider quality, and complete List freshness. Keep the predicate bounded until a labelled benchmark exists.

## 033 — Clarify Audi momentum warning

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` two GPToday/RacingNews365 cards in the latest Today sample shared `Audi issue dampener following bright F1 run`, but both displayed the generic `奥迪相关报道出现新进展` title.
- **Evidence:** `verified` both linked rows contained the same full headline and available article evidence describing four consecutive scoring races followed by Allan McNish tempering expectations; the issue is title clarity, not a historical Story merge.
- **Hypothesis:** an exact headline predicate can expose the concrete momentum warning without broad translation or database mutation.
- **Change:** added one deterministic `_translate_title()` branch and the identical read-time display gate. No source, schema, API, provider, budget, or stored-row change.
- **Validation:** `verified` local 30 focused / 87 full tests, remote 71 tests, compileall, mobile typecheck, service restart, database integrity, six-request API sampling, and real Expo Web Today/detail DOM smoke passed; browser error/warn logs were empty.
- **Result:** `verified` the fixed 100-card replay changed generic display titles 62 → 60; both Audi cards render `奥迪连续四场得分后为近期F1势头降温`. Twikit recovered to healthy after one transient restart window; no new source or AI request was introduced.
- **Commit:** `d56b9c6 fix(headlines): clarify Audi momentum warning`
- **Ceiling:** `unverified` broader multilingual semantics, global accuracy/readability, live-provider quality, and complete List freshness. Keep the exact predicate bounded until a labelled benchmark exists.

## 034 — Clarify Ralf Schumacher jet-ski accident headline

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the real Today 100 contained a BREAKING Ralf Schumacher jet-ski accident Story with two linked sources and available fulltext evidence, but the card title was the generic `F1相关报道出现新进展`.
- **Hypothesis:** a narrow driver + jet-ski + accident predicate can expose the concrete event without broad translation or database mutation.
- **Change:** added one deterministic `_translate_title()` branch and the identical existing read-time display gate. No source, schema, API, provider, budget, or stored-row change.
- **Validation:** `verified` local 87 tests, remote 71 tests, compileall, service restart, source/health checks, database integrity, six-request API sampling, mobile typecheck, and real Expo Web Today/detail DOM smoke passed; browser error/warn logs were empty.
- **Result:** `verified` fixed replay generic titles 61 → 60; the post-deploy rolling API sample rendered `拉尔夫·舒马赫遭遇喷气式摩托艇事故` and measured 59/100 generic titles after new data arrived. No provider or extra source request was introduced.
- **Commit:** `ae074f3 fix(headlines): clarify Ralf Schumacher jet-ski accident`
- **Ceiling:** `unverified` broader multilingual semantics, global accuracy/readability, live-provider quality, and complete List freshness. Keep this predicate bounded until a labelled benchmark exists.

## 035 — Clarify Italian Grand Prix schedule headline

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the real Today 100 contained a two-source `2026 F1 Italian Grand Prix - Monza Time Schedule` Story with available fulltext, but the card title was the generic `意大利大奖赛相关报道出现新进展`.
- **Hypothesis:** a narrow 2026 Italian Grand Prix + Monza + schedule predicate can expose the concrete timetable without broad translation or database mutation.
- **Change:** added one deterministic `_translate_title()` branch and the identical existing read-time display gate. No source, schema, API, provider, budget, or stored-row change.
- **Validation:** `verified` local 87 tests, remote 71 tests, compileall, service restart, source/health checks, database integrity, six-request API sampling, mobile typecheck, and real Expo Web Today/detail DOM smoke passed; browser error/warn logs were empty.
- **Result:** `verified` fixed replay generic titles 59 → 58; the post-deploy rolling API sample rendered `2026年F1意大利大奖赛蒙扎赛程一览` and measured 57/100 generic titles after new data arrived. No provider or extra source request was introduced.
- **Commit:** `982e248 fix(headlines): clarify Italian GP schedule`
- **Ceiling:** `unverified` broader multilingual semantics, global accuracy/readability, live-provider quality, and complete List freshness. Keep this predicate bounded until a labelled benchmark exists.

## 036 — Clarify Red Bull chemistry headline

- **Decision:** ACCEPTED, monitor
- **Problem:** `verified` the real Today 100 contained a two-source Red Bull/Mekies/Verstappen Story with available fulltext, but the card used the generic `马克斯·维斯塔潘相关报道出现新进展` title.
- **Hypothesis:** an exact good-chemistry + rebuild predicate can expose the concrete relationship and team context without broad translation or database mutation.
- **Change:** added one deterministic `_translate_title()` branch and the identical existing read-time display gate. No source, schema, API, provider, budget, or stored-row change.
- **Validation:** `verified` local 30 focused / 87 full tests, remote 71 tests, compileall, mobile typecheck, service restart, database integrity, six-request API sampling, and real Expo Web Today/detail DOM smoke passed; browser error/warn logs were empty.
- **Result:** `verified` fixed replay generic titles 59 → 58; Story `story_45009b062c2f` rendered `梅基斯与维斯塔潘默契良好，红牛持续重建` after deployment. No provider or extra source request was introduced.
- **Commit:** `b59f9e2 fix(headlines): clarify Red Bull chemistry story`
- **Ceiling:** `unverified` broader multilingual semantics, global accuracy/readability, live-provider quality, and complete List freshness. Keep this predicate bounded until a labelled benchmark exists.
