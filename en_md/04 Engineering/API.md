# API

## Read endpoints

- `GET /api/health` — includes non-secret `ai_provider`, `ai_enabled` and `ai_model` status.
- `GET /api/stories?section=today|latest|developing&limit=...`
- `GET /api/stories/{story_id}`
- `POST /api/stories/{story_id}/editorial-draft?supporting_limit=4` — run the fact-pack-first editorial pipeline and save a review draft; the response contains no raw source body.
- `GET /api/stories/{story_id}/editorial-draft` — read the latest saved draft and final audit.
- `GET /api/search?q=...`
- `GET /api/sources`
- `GET /api/model-test/config` — returns configured model-test profiles without API keys.
- `POST /api/model-test/run` — fetches one public RSS item and its full article, then compares selected server-side provider profiles; response contains analysis, plain translation, rewrite and timings, but no raw article body or keys.

`GET /model-test` serves the local-only comparison page. The model-test path is isolated from Story persistence and the publication pipeline.

## Operational endpoints

- `POST /api/ingest?use_ai=false` triggers a registry fetch without per-item AI calls; use the editorial-draft endpoint afterward for staged MiniMax drafting. `use_ai=true` preserves the existing Story-enrichment compatibility path.

Responses expose Story fields, evidence/source links, timestamps and status. They do not expose provider keys or full third-party article bodies. Editorial drafts are review artifacts; `ready_to_publish` is false whenever attribution, certainty or similarity/structure gates fail.

Story list responses include `story_type`, `timeline_enabled`, `title_zh`, `summary_zh`, `body_zh`, body provider/coverage metadata, entity/source counts and timestamps. A detail response includes the current Story body and source evidence. Timeline data is returned only when `timeline_enabled=true`; Standalone Stories do not receive a placeholder timeline. Source records expose only a bounded excerpt plus full-text status, not the stored full text.

`POST /api/ingest` attempts bounded linked-page extraction for each newly discovered Content. The response reports extraction status and affected Story body refreshes. Existing Content is not fetched repeatedly by a normal ingest pass.

## Related

[[ARCHITECTURE]] · [[DATA_MODEL]] · [[USER_EXPERIENCE]] · [[OPERATIONS]] · [[CODE_MAP]] · [[V1_ACCEPTANCE]]
