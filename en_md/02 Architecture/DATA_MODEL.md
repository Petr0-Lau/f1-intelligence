# Data Model

The initial schema is relational and migration-backed. SQLite is the local runtime; table shapes are PostgreSQL-compatible except for generated search indexes.

## Entities

- `sources`: name, type, homepage, feed URL, language, country, tier, enabled, fetch interval, auth flag and health timestamps.
- `contents`: source, external/canonical URL, external ID (`tweet_id` for X), title, RSS excerpt, optional cleaned fulltext, fulltext status, author, language, published/fetched/discovered timestamps and content hash.
- `stories`: bilingual title/summary/body, `STANDALONE` or `DEVELOPING` type, timeline flag, status, category, importance, first/last seen, source count, body generation metadata and timestamps.
- `claims`: content/story claim text, subject/action/event, certainty, confirmation and structured payload.
- `entities`: normalized name, type and aliases.
- `story_contents`: relationship, primary/first-report flags and timestamp.
- `story_events`: event type, significance, title/description, occurred/event time, supporting Content IDs and source content link.
- `editorial_drafts`: structured generated draft and final audit JSON linked to a Story; raw source bodies are not copied into the draft record.
- `content_entities`, `story_entities`: many-to-many entity links.
- `race_weekends`: reserved association for a future weekend hub; no hub UI in V1.

## Invariants

- `contents.canonical_url` is unique when present.
- `contents.content_hash` is unique per source where usable.
- X `tweet_id` is the ingestion identity across X sources. Historical cross-source duplicates are retained as evidence; new X content is rejected at the ingestion boundary before Story/AI processing.
- `contents.fulltext` is never returned as an unbounded source article by the API; `content_fulltext_status` states whether it is available.
- A `story_contents` pair is unique.
- Story source count is derived from linked content, not user input.
- Claim certainty and confirmation are stored separately.
- Every Story has a non-empty `body_zh`; legacy rows are marked `story_body.legacy.v0`/`RSS_ONLY` until local backfill runs.
- `occurred_at` remains the stored event-time field; the API exposes the compatible `event_time` alias.
- Deleting a source does not silently delete its evidence or Story.

## Migration policy

Migrations live under `backend/db/migrations/` and run in numeric order. Startup fails on a missing or partially applied migration; there is no `create_all()` fallback.

## Related

[[ARCHITECTURE]] · [[INGESTION]] · [[STORY_ENGINE]] · [[AI_PIPELINE]] · [[API]] · [[DECISIONS]] · [[CODE_MAP]]
