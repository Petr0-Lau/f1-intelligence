# Development Log

## 2026-08-26 — Discovery and Gate 0

- Read the full V1 goal brief from the referenced attachment.
- Confirmed the repository is an empty Git repository with no product files or commits.
- Confirmed Python 3.9.6, FastAPI/Pydantic/feedparser/Uvicorn/pytest imports, Node.js 24.16.0 and npm 11.13.0.
- Confirmed PostgreSQL, Redis, Docker and Agent-Reach CLI are not installed.
- Searched `/Users/petr0` for `.obsidian`; no existing vault was found. The repository root is the single project knowledge-base folder.
- Read Agent-Reach current `main` metadata, install guide, llms.txt and relevant RSS/web/Twitter/Reddit/YouTube channel implementations. Current version verified as 1.5.0; Python >=3.10.

Next: implement the smallest backend vertical slice and verify it before adding client code.

## 2026-08-26 — Initial source probe

- Verified six parseable F1 RSS sources: BBC Sport, RaceFans, F1i.com, The Race, Autosport and Motorsport.com.
- Rejected the probed FIA feed because it returned no entries and rejected the PlanetF1 candidate because it returned 404.
- This is a reachability/parseability check only; source quality and long-term health remain operational checks.

## 2026-08-26 — Backend and client vertical slice

- Added migration-backed SQLite schema, FastAPI read/ingest endpoints, RSS adapters, canonical URL/content-hash deduplication, structured heuristic enrichment, conservative Story matching and timeline events.
- Real smoke run fetched 232 items from six feeds, created 204 Stories, 11 new developments and 8 same-Story associations; a second run inserted zero new Content.
- Fixed a false-merge root cause by requiring event/title-language overlap instead of shared team/driver terms alone; added regression coverage.
- Added Expo/React Native client with Today, Latest, Search, Story Detail and original-source links. Clean Browser QA passed at 390×844 after fixing CORS and aligning Expo dependencies.
- Verified `pytest` (5 passed), TypeScript, Expo export and `expo-doctor` (21/21). Live AI, device builds and production deployment remain unverified.
- Added a 36-case / 72-title reviewed fixture. The first deterministic baseline is 19/36 exact labels; all 10 `UNRELATED` cases stayed non-mutating, so the fallback is conservative but not yet editorially accurate enough for final acceptance.
- Added bounded source retry/logging and source-scoped Content IDs so syndicated URLs from different sources are preserved as separate evidence. Fresh real run again produced 232 new items on pass one and zero on pass two.

## 2026-08-26 — Final local V1 evidence and matcher hardening

- Expanded and live-probed the registry to 30 RSS sources. The final clean three-pass run fetched 941 items from 30 healthy sources, created 779 Stories, 857 claims and 797 timeline events; pass two and pass three inserted zero new Content.
- Fixed three observed false-positive classes at shared boundaries: title-only match features prevent long RSS excerpts from polluting Story identity; explicit different events block cross-event mutation while missing event labels remain matchable; roundup/Q&A/live-blog candidates remain non-mutating; `didn't understand` is no longer a claim negation; and FIA WRC articles are rejected even when their footer mentions Formula 1.
- Added the executable 36-case / 72-title matcher evaluator. All 36 cases fall within their reviewed labels; ambiguous title-only pairs explicitly allow `RELATED_STORY`. The focused contradiction regression passes, but the final live sample contained no contradiction pair.
- Manually inspected 20 multi-source Stories from the final database. Original source links and timelines were present; no broad-roundup-to-narrow Story mix was found. Generic Chinese fallback titles and conservative splits are documented ceilings, not live-AI claims.

## 2026-08-26 — AI provider adapter

- Added server-only `openai_compatible` configuration through `AI_PROVIDER_API_KEY`, `AI_PROVIDER_BASE_URL`, `AI_PROVIDER_MODEL`, timeout and bounded retry settings. No key is committed or exposed to the mobile client.
- Added Chat Completions JSON mode, untrusted-source prompt boundaries, response-size limit, transport/429/5xx retry and Pydantic validation. Valid output is marked `live`; absent configuration stays `heuristic`; invalid or unavailable output is marked `fallback`.
- Local HTTP mock contract tests verified Bearer authentication, model/response format, structured output acceptance and invalid-output fallback. A real provider call was pending until the MiniMax configuration below.

## 2026-08-26 — MiniMax live provider verification

- Configured the server-only ignored `.env` for MiniMax `MiniMax-M3` through `https://api.minimaxi.com/v1`; the API key is not committed, logged, stored in SQLite or sent to the mobile app.
- Disabled JSON mode and enabled MiniMax reasoning split; added a bounded `max_completion_tokens` request field.
- A minimal real request returned structured output with `provider_status=live`, `model=MiniMax-M3`, Chinese title output and a validated claim.
- A one-item real ingestion probe persisted `provider_status=live` and `model=MiniMax-M3` in SQLite. API health returned `ai_enabled=true` and `ai_model=MiniMax-M3` without exposing the key.
- Full 30-source live enrichment, provider quality, cost, rate-limit behavior and production deployment remain unverified.

## 2026-08-27 — Fact-pack-first editorial Provider

- Added typed `FactPack`, `ResearchedFactPack`, `EditorialAngle`, `IndependentOutline`, `ArticleDraft` and editorial audit contracts.
- Added `NewsAIProvider` stages for fact extraction, claim classification, supplied-source research, independent angle/outline, structured composition, attribution, certainty and similarity audits.
- Raw source text is passed only to extraction and post-write local similarity checks; the writing prompt contains structured facts and editorial planning data only.
- Added source binding at extraction, paragraph-level fact/source references and `publishArticle` fail-closed behavior. Local tests now cover the writer boundary, copied-phrase detection, uncertainty/attribution failures and the final gate.
- Local verification: `pytest` 21 passed and `compileall` passed. Live multi-stage MiniMax article quality is not claimed.
- Added a fail-closed data migration for legacy fallback drafts so previously saved non-live results cannot remain publishable.

## 2026-08-28 — Isolated Model Test Lab

- Added a local-only `/model-test` page and `/api/model-test/*` endpoints for comparing server-configured OpenAI-compatible providers on one RSS item and its linked full article.
- Each selected provider receives the same article and editable analysis requirements; the result exposes structured analysis, plain Chinese translation, independent rewrite and RSS/body/model/total timings.
- Provider keys stay in `MODEL_TEST_PROVIDERS_JSON`; the page receives only profile metadata. The utility does not write SQLite, enter the Story/editorial pipeline or publish.
- Public HTTP(S) URL validation reduces SSRF risk. Articles over 24,000 characters stop before model calls instead of returning a misleading partial translation. Local tests: 26 passed; browser page, failure state and mobile width verified. Live multi-provider comparison remains unverified.

## 2026-08-28 — Story body and selective timeline update

- Added bounded linked-page extraction with `AVAILABLE`, `RSS_ONLY`, `BLOCKED` and `FAILED` states; RSS remains the discovery/evidence fallback when full text is unavailable.
- Added Story `story_type`, `timeline_enabled`, `body_zh`, body version/provider/coverage metadata and event significance/title/description/supporting-content fields through migrations `003_story_body_and_fulltext.sql`, `004_story_timeline_cleanup.sql` and `005_story_relationship_cleanup.sql`.
- New Stories are Standalone without timeline events. A meaningful later update, confirmation, denial or contradiction upgrades the Story to Developing and adds a selective event; ordinary commentary/background/reposts remain source evidence.
- Ingestion refreshes affected Story bodies; the local path is explicitly evidence-bounded when the provider or full text is unavailable. The mobile detail view now renders body, coverage and conditional timeline.
- Added local regressions for article extraction, RSS-only fallback, Standalone behavior and a later update. Live full-text coverage and live generated-body editorial quality remain unverified.

## 2026-08-29 — Per-source RSS scheduler

- Added a FastAPI lifecycle task that checks enabled sources on a short wake-up loop and honors each source's configured fetch interval.
- Automatic discovery defaults to heuristic processing (`F1_RSS_SCHEDULER_USE_AI=false`) so new RSS evidence is not blocked by paid AI latency or quota.
- Added a process-local ingestion lock and due-source tests; SQLite deployment should keep the scheduler enabled in one backend process.
- Agent-Reach remains an uninstalled optional source adapter and is not part of the automatic RSS path.

## Related

[[PROJECT]] · [[ROADMAP]] · [[V1_ACCEPTANCE]] · [[SOURCE_REGISTRY]] · [[DECISIONS]] · [[OPEN_ISSUES]] · [[CODE_MAP]]
