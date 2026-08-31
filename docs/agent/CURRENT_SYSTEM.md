# F1 Intelligence — Current System

## Scope and guardrails

- `verified` The product is Story-first: source content is evidence and Story is the user-facing object.
- `verified` RSS/official sources are preferred. X ingestion stays behind `backend/sources/` and produces internal `RawContent`.
- `verified` The runtime uses FastAPI plus SQLite in one user-systemd process. No distributed queue, telemetry, account system, or automatic publishing is in scope.
- `verified` Schema changes require numbered migrations and a matching update to `02 Architecture/DATA_MODEL.md`.
- `verified` Uncertain Story matches stay separate; false merges are costlier than duplicates.

## Runtime snapshot — 2026-08-31

- `verified` The backend service is active on `127.0.0.1:8765`.
- `verified` The scheduler runs source polling; the X source interval is 120 seconds.
- `verified` AI is disabled in the running service, so current story bodies use the deterministic heuristic path.
- `verified` Local Expo Web clients may use any `localhost` or `127.0.0.1` port; non-local browser origins remain rejected.
- `verified` A confirmed Story display cannot be downgraded by a later unconfirmed update. Denials and contradictions still replace the display so they remain visible.
- `verified` A prior process observed the Twikit List timeline endpoint returning upstream HTTP 404; the member-rotation fallback remains available and rate-limit safe.
- `verified` The current remote process is successfully reading the direct List timeline (94 parsed tweets per observed poll) with `fallback_count=0`; this path does not prove full member coverage.
- `verified` The heuristic editorial path assigns each fact to one certainty-appropriate outline section and removes exact duplicate paragraphs before persisting a Story body.
- `verified` The relevance boundary rejects explicit non-F1 series coverage unless the title supplies an F1 anchor or a recognized F1 entity; it acts before Story creation for future intake.
- `verified` The same relevance boundary now recognizes standalone `Indy` and bounded Euro RX title variants; the API read path hides only historic Stories whose linked titles are all explicit non-F1 markers, preserving stored evidence and F1 crossover items.
- `verified` The relevance boundary now also rejects the narrow strong non-F1 contexts observed in production (`Milwaukee Mile`, `RAV4`, `Civic`, `Super Duty`) unless the title carries an explicit F1 anchor; F1 crossover titles remain eligible.
- `verified` A specific, exact source title with a shared extracted entity now attaches as supporting evidence even when no topic marker was recognized; broad roundup titles remain non-mutating.
- `verified` The deployed reader now exposes rotation-based full-List freshness in `/api/health` without changing the one-member-per-poll cadence. A previous live snapshot saw 80 members, 2 members read in the reset rotation, 0 completed rotations, primary healthy, and 0 fallback; the counters reset on restart.
- `verified` ESPN's repeated empty-feed/WAF failures are now polled every 3600 seconds instead of 600; the source remains enabled and startup seeding persists the interval. This is a request-volume mitigation, not a coverage recovery.
- `verified` A prior remote health snapshot at 2026-08-31T02:02:11Z reported Twikit primary healthy, 80 members, 0/80 in the current rotation, 0 completed rotations, oldest unread age 61 seconds, and 0 fallback.
- `verified` The ingestion loop retries up to 20 stored Content rows left at `relevant=NULL` with empty enrichment, using deterministic `RawContent`-bounded enrichment and no live-model call. The first observed F1LATAM row is now attached to a Story; explicit `relevant=0` evidence is untouched.
- `verified` The latest remote health snapshot at 2026-08-31T02:36:30Z reports Twikit primary healthy, 80 members, 0/80 in the current rotation, 0 completed rotations, oldest unread age 125 seconds, and 0 fallback; counters reset after the controlled restart.
- `verified` After the relevance experiment, the remote Latest feed no longer contains the three observed Milwaukee Mile/consumer-vehicle marker cards; stored Content and Story evidence was not deleted.
- `verified` Iteration 015 extends the deterministic headline path with observed Ralf Schumacher, Liam Lawson, and Jack Doohan aliases plus accident/interview predicate coverage; this affects future intake only and does not rewrite stored Stories.
- `verified` After the iteration 015 restart, Twikit remained the active healthy primary: 182 tweets observed since restart, 16 new, 166 duplicates, and `fallback_count=0`; the legacy List timeline 404 remains expected and full-List freshness is still unverified.
- `verified` Mixed full-text bodies remain on the conservative summary-plus-coverage fallback: a read-only replay of 10 real mixed Stories produced longer but contaminated/raw candidates, so no body path change was accepted.
- `verified` Iteration 017 keeps NewsOnF1 enabled but persists a 3600-second fetch interval after the observed application-path read timeout; this reduces retry pressure while retaining recovery.
- `verified` After the iteration 017 restart, the service is active/enabled and Twikit remains the active healthy primary: the latest snapshot saw 184 duplicate tweets, 0 new, 0 consecutive failures, and `fallback_count=0`.
- `verified` The latest production source query has 28/30 enabled RSS sources healthy; ESPN remains HTTP 403 and NewsOnF1 remains a timeout state with a prior success and the new 3600-second interval.
- `verified` Iteration 020 raises `f1-analysis` from a 1200-second to a 3600-second interval after three observed HTTP failures in 24 hours, including HTTP 429; the source remains enabled for recovery.
- `verified` After the iteration 020 restart, the service is active/enabled, the `f1-analysis` interval persisted at 3600 seconds, and Twikit remained healthy primary with direct timeline freshness marked `timeline_unverified` and zero fallback.
- `verified` Iteration 018 extends the deterministic heuristic only for observed Japanese F1 names, the Italian GP spelling, and explicit Japanese headline signals; it affects future intake and does not rewrite stored Stories.
- `verified` Replaying the same 50 remote `title_en` values through the deployed heuristic reduced generic fallback titles from 32 to 28 (64% to 56%); the stored API sample remains 38/50 because no historical rows were mutated.
- `verified` After the iteration 018 restart, the service is active/enabled and Twikit remains primary healthy: the latest snapshot saw 94 duplicate tweets, 0 new, 0 consecutive failures, and `fallback_count=0`.
- `verified` Iteration 019 exposes direct List timeline reads in `/api/health` as `freshness_mode=timeline_unverified` with the last success time, read count, and parsed item count; health checks now report `ISSUE-002` instead of silently returning an empty freshness payload.
- `verified` After the iteration 019 restart, the service remained active/enabled; two observed direct timeline reads returned 94 items each, Twikit stayed healthy primary, and `fallback_count=0`.
- `verified` A follow-up heuristic guard now requires word boundaries for ASCII team/circuit aliases, preventing `spa` in `España` from becoming a false Spa-Francorchamps entity; non-ASCII aliases retain substring matching.
- `verified` Today ranking now derives a bounded category/status importance component for rows still carrying the schema default `0.5`; explicitly stored non-default scores remain authoritative and no historical rows are rewritten.
- `verified` The shared non-F1 boundary now removes `SkySportsF1`/`Sky Sports F1` broadcaster branding before checking for a real F1 title anchor, so an IndyCar/Milwaukee promotion is not admitted solely by the account name; explicit F1 titles and crossover entities remain eligible.
- `verified` After iteration 022 deployment, the remote service remained active/enabled; the Latest 100 sample contained 0 explicit IndyCar/Milwaukee/MotoGP/Formula E/NASCAR marker cards, down from 1 before deployment. No stored evidence was deleted.
- `verified` Iteration 023 adds a read-time 0.75 multiplier only for `@`-prefixed titles containing the observed social-promotion markers (for example magazine, collection, or live-show promotion language). The deployed Today top 20 contains no obvious promotion in the fixed sample; Latest intentionally remains freshness ordered and can still show such posts.
- `verified` Iteration 023 changed no source adapter, scheduler, database, API contract, AI provider, or frontend code; no historical evidence was rewritten.
- `verified` Final post-deploy health at 2026-08-31T04:53:11Z still reports Twikit as the active healthy primary: 282 tweets observed (0 new, 282 duplicates), zero consecutive failures, zero fallback, and three direct timeline reads of 94 items; this remains an observation point, not full-list freshness proof.
- `unverified` Freshness over the complete private List is not yet measured over a full rotation and must not be described as real-time coverage.

- `verified` Iteration 024 adds a conservative boundary for non-live heuristic `FULLTEXT` bodies: future writes clear source-language drafts to the existing summary-plus-coverage fallback, while the API applies the same display rule to historic rows without rewriting the database. Live provider bodies remain unchanged.
- `verified` The API display path checks body metadata before cleaning/scanning historical text, avoiding a full-body pass on list requests. The final remote Today latency sample was 451.79 ms median (20 sequential requests) versus 441.78 ms in iteration 023; this small sample shows no material regression.
- `verified` After the iteration 024 restart, the service remained active/enabled and Twikit remained the healthy primary: 96 tweets observed (0 new, 96 duplicates), zero consecutive failures, zero fallback, and one direct timeline read of 96 items.

- `verified` Iteration 025 adds four narrowly observed English headline phrase branches to the heuristic writer and a display-only API retranslation for those phrases when historic Chinese titles are generic. The API also aligns the leading `summary_zh` text; stored Stories, source evidence, and live-provider output are unchanged.
- `verified` The broad historical reparse was rejected after Today/Latest latency reached about 1.4 s; the final phrase gate returned stabilized Today/Latest medians of 463.22/460.48 ms, close to the prior ~452 ms path.
- `verified` Final iteration 025 health remained active/enabled with Twikit primary healthy, 96 observed/0 new/96 duplicate tweets, zero fallback, and direct List freshness `timeline_unverified`.

- `verified` Iteration 026 adds one measured Story-matching guard: the observed `power and influence` phrase must occur in both titles, with at least two shared concrete entities and 0.30 title overlap before returning `SAME_STORY`.
- `verified` The real RacingNews365 article and its `@Racingnews365c` List post previously classified as `RELATED_STORY` at 0.542 and occupied two Stories; the deployed replay now classifies them as `SAME_STORY` at 0.99. A temporary in-memory attach replay selected the existing Story; production rows were not merged or rewritten.
- `verified` Iteration 026 remote tests (70), local tests (86), compileall, and mobile typecheck passed. The service remains active/enabled and Twikit remains primary healthy with zero fallback; full List freshness remains `timeline_unverified`.

- `verified` Iteration 027 tightens the deterministic accident headline boundary: `injured` alone no longer implies a crash, `pit` requires a word boundary, idiomatic `by accident` is excluded, and watercraft incidents do not inherit a Grand Prix context. A neutral `F1` subject is used when no driver/team is identified.
- `verified` Replaying the same 15 real accident/injury titles that exposed the issue reduced invented default race context 8 → 0, injured-only false accidents 2 → 0, `hospital`→strategy false positives 1 → 0, and idiomatic `by accident` crashes 1 → 0. Event-specific Dutch GP crash output remained intact; no stored rows were rewritten.
- `verified` Iteration 027 remote tests (70), local tests (86), compileall, and mobile typecheck passed. The service is active/enabled and Twikit is primary healthy with 0 fallback; full List freshness remains `timeline_unverified`.
- `verified` Iteration 028 adds one bounded deterministic headline branch for the observed `silly season` + Verstappen + deal wording. The API display gate includes the same phrase, so two historic generic cards render a specific title without changing stored Stories.
- `verified` Iteration 028 remote health remained active/enabled: Twikit primary healthy, 97 items in the latest direct read, 0 new, 97 duplicates, 0 fallback, and `timeline_unverified` full-List freshness. Database integrity remained 0 duplicate links, 0 orphan Stories, and 0 relevant-unlinked Content.
- `unverified` Iteration 028 only measures this exact phrase family; broader generic-title semantics, multilingual headline quality, and complete List freshness remain open.

- `verified` Iteration 029 adds two exact Norris contract-headline branches (`'dead' F1 driver market` and `interest from elsewhere`) plus the existing display-only phrase gate; the remote Today 30-card sample's generic fallback count moved 14 → 12, with stored Stories left unchanged by the display path.
- `verified` Iteration 029 final runtime remained active/enabled: 30 sources enabled, 29 healthy with ESPN as the only enabled error; Twikit primary healthy with 194 tweets observed (2 new, 192 duplicates), zero fallback, and `timeline_unverified` freshness after two 97-item direct reads.
- `verified` Iteration 029 database integrity remained clean: 3,558 Contents, 2,565 Stories, 2,651 Claims, 2,651 Story-content links, 51 Story-event links, 0 orphan Stories, and 0 orphan Story-content links.
- `unverified` Iteration 029 measures only the two observed Norris phrase families; broader multilingual title quality, complete List freshness, and live-provider quality remain open.

- `verified` Iteration 030 adds one narrowly observed Story-matching guard for the `most challenging` Liam Lawson/Red Bull wording. It recovers entities from the Story title only inside this guard, preserving the broader matcher and stored evidence.
- `verified` On the three real Lawson Stories, all six directional pair replays now return `SAME_STORY` at 0.99–1.0; a read-only attach replay selects the existing `gptoday` Story with no new Story created.
- `verified` Iteration 030 remote runtime stayed active/enabled with Twikit primary healthy, 94 tweets in the latest read, zero fallback, and `timeline_unverified` full-List freshness; database integrity remained 0 duplicate pairs / 0 orphan Stories / 0 orphan Story-content links.
- `unverified` Historic duplicate Lawson rows remain intentionally unmerged; broader fuzzy/multilingual clustering and complete List freshness remain open.

## Overnight operating rule

Each heartbeat observes first, selects at most one high-value hypothesis, makes a reversible branch-local change only when a measurable baseline exists, tests it, and records keep/revert evidence. Level 3 operations and paid-model expansion require an entry in `NEEDS_USER_APPROVAL.md`.

## Iteration 031 — multilingual Antonelli headline coverage

- `verified` The deterministic headline path now recognizes the observed Kimi Antonelli 2025-difficulty/2026-championship wording in English, Portuguese, and Italian when the driver, both years, and a difficulty signal are present.
- `verified` The same narrow predicate is allowed at the read-time display boundary for historic generic rows; it does not broaden generic replay or change API contracts.
- `verified` Remote service restarted active with Twikit primary healthy and zero fallback; no source or model call was added.
- `unverified` This covers only the observed Antonelli phrase family; broader multilingual headline accuracy and full List freshness remain open.

## Iteration 032 — Pirelli/Alonso safety headline coverage

- `verified` A fixed 100-card Today snapshot contained two identical Pirelli/Fernando Alonso safety-report cards using the generic Chinese fallback; the concrete source headline names unusual failure and resumed safety talks.
- `verified` One narrow Pirelli + Alonso + safety-talks + failure predicate now produces `费尔南多·阿隆索异常故障后倍耐力准备重启F1安全讨论` at intake and at the existing read-time display boundary. Historic Stories remain separate and unchanged.
- `verified` The fixed replay reduced generic display titles 64 → 62; both matching cards became concrete. No source, schema, API contract, prompt, provider, or budget change was made.
- `unverified` The final remote restart snapshot had Twikit primary `degraded` after one timeout with no fallback; full List freshness and broader multilingual headline quality remain open.

## Iteration 033 — Audi momentum headline coverage

- `verified` The latest Today 100 snapshot contained two GPToday/RacingNews365 cards with the identical Audi headline and full article evidence, but both used the generic Chinese fallback.
- `verified` One exact `Audi issue dampener following bright F1 run` predicate now produces `奥迪连续四场得分后为近期F1势头降温` at intake and through the existing read-time display boundary. Historic Stories remain separate and unchanged.
- `verified` The fixed replay reduced generic display titles 62 → 60; no source, schema, API contract, prompt, provider, or budget change was made.
- `verified` Twikit recovered after the prior transient timeout and finished healthy with 93 observed/0 new/93 duplicate tweets and zero fallback; full List freshness remains `timeline_unverified`.

- `verified` Final post-report recheck: Twikit remained healthy with 186 observed/0 new/186 duplicate tweets, two direct 93-item reads, zero fallback, and `timeline_unverified` freshness; 29/30 enabled RSS sources were healthy with ESPN as the sole empty-feed error.

## Iteration 034 — Ralf Schumacher jet-ski accident headline coverage

- `verified` The real Today 100 snapshot contained a BREAKING Ralf Schumacher jet-ski accident Story with two linked sources and one available fulltext source, but its stored Chinese title was the generic `F1相关报道出现新进展`.
- `verified` One narrow Ralf Schumacher + jet-ski + accident/crash/capsize predicate now produces `拉尔夫·舒马赫遭遇喷气式摩托艇事故` at intake and through the existing read-time display boundary. Historic Stories and source evidence remain unchanged.
- `verified` The fixed replay reduced generic display titles 61 → 60. The rolling post-deploy API sample measured 59/100 generic titles after new content arrived; this is not treated as a like-for-like benchmark.
- `verified` Remote tests (71), local tests (87), compileall, mobile typecheck, service health, database integrity, API latency sampling, and real Expo Web DOM smoke passed. Twikit recovered healthy with 91 observed/0 new/91 duplicate tweets and zero fallback; full List freshness remains `timeline_unverified`.
- `unverified` Broader multilingual headline accuracy, live-provider quality, and complete List freshness remain open; keep the predicate bounded until a labelled benchmark exists.

- `verified` Final post-report recheck: service remained active/enabled with `/api/health` `ok`; Twikit was healthy at 367 observed / 2 new / 365 duplicate tweets, zero fallback, four direct reads with 93 items in the latest read, and `timeline_unverified` freshness. Enabled RSS health remained 29/30 with ESPN as the sole empty-feed error.
- `verified` Final database recheck: 3,603 Contents, 2,599 Stories, 2,687 Claims, 2,687 Story-content links, and 53 Story-event links; duplicate links, orphan Stories/links, and relevant-unlinked Content remained 0/0/0.

## Iteration 035 — Italian Grand Prix schedule headline coverage

- `verified` The real Today 100 snapshot contained a two-source `2026 F1 Italian Grand Prix - Monza Time Schedule` Story with available fulltext, but its stored Chinese title was the generic `意大利大奖赛相关报道出现新进展`.
- `verified` One narrow 2026 Italian Grand Prix + Monza + schedule predicate now produces `2026年F1意大利大奖赛蒙扎赛程一览` at intake and through the existing read-time display boundary. Historic Stories and source evidence remain unchanged.
- `verified` The fixed replay reduced generic display titles 59 → 58. The rolling post-deploy API sample measured 57/100 generic titles after new content arrived; this is not treated as a like-for-like benchmark.
- `verified` Remote tests (71), local tests (87), compileall, mobile typecheck, service health, database integrity, API latency sampling, and real Expo Web DOM smoke passed. Twikit recovered healthy with 184 observed/1 new/183 duplicate tweets and zero fallback; full List freshness remains `timeline_unverified`.
- `unverified` Broader multilingual headline accuracy, live-provider quality, and complete List freshness remain open; keep the predicate bounded until a labelled benchmark exists.

## Iteration 036 — Red Bull chemistry headline coverage

- `verified` The real Today 100 contained a two-source `Red Bull has 'good chemistry' as Laurent Mekies and Max Verstappen continue rebuild` Story with available fulltext, but its card title was the generic `马克斯·维斯塔潘相关报道出现新进展`.
- `verified` One exact Red Bull + Laurent Mekies + Verstappen + good-chemistry predicate now produces `梅基斯与维斯塔潘默契良好，红牛持续重建` at intake and through the existing read-time display boundary. Historic Stories and source evidence remain unchanged.
- `verified` The fixed replay reduced generic display titles 59 → 58; the post-deploy API card rendered the concrete title. No source, schema, API, provider, budget, or stored-row change.
- `verified` Remote service recovered active/enabled with Twikit primary healthy after one direct 92-item read, 0 fallback, and `timeline_unverified` full-List freshness; 29/30 enabled RSS sources were healthy with ESPN as the sole error.
- `unverified` Broader multilingual headline accuracy, live-provider quality, and complete List freshness remain open; keep this predicate bounded until a labelled benchmark exists.

- `verified` Final post-report recheck: service remained active/enabled and `/api/health` stayed `ok`; database integrity remained clean with 0 duplicate Story-content links, 0 orphan Stories, 0 orphan links, and 0 relevant-unlinked Content.

- `verified` Final stopped-round snapshot: service remained active/enabled and `/api/health` stayed `ok`; Twikit primary was healthy at 644 observed / 3 new / 641 duplicate tweets, seven direct 92-item reads, zero fallback, and `timeline_unverified` freshness. Enabled RSS health was 29/30 with ESPN the sole empty-feed error. Database held 3,618 Contents, 2,607 Stories, 2,696 Claims, 2,696 Story-content links, and 55 Story-event links; integrity remained clean (0 duplicate links / 0 orphan Stories / 0 orphan links / 0 relevant-unlinked Content).

- `verified` Final handoff check after the documentation commit: `/api/health` remained `ok`; Twikit primary was healthy at 735 observed / 5 new / 730 duplicate tweets, eight direct reads with 91 latest items, zero fallback, and `timeline_unverified` freshness. Enabled RSS health remained 29/30 with ESPN the sole error. Database held 3,622 Contents, 2,610 Stories, 2,699 Claims, 2,699 Story-content links, and 55 Story-event links; integrity remained clean.
