# Architecture

## Decision

Use a modular monolith: FastAPI backend, SQLite for the first runnable local slice, Expo/React Native client, and replaceable source/AI adapters. PostgreSQL/pgvector and a queue are deferred until a measured need or deployment target requires them.

## Flow

```mermaid
flowchart TD
  Feed[Official/RSS/Web sources] --> Adapter[Source adapters]
  Adapter --> Raw[RawContent]
  Raw --> Normalize[Normalize + deduplicate]
  Normalize --> Article[Article extraction for new URLs]
  Article --> AI[Fact extraction + claim classification]
  AI --> Match[Conservative Story matcher]
  Match --> Synthesis[Story synthesis + optional timeline]
  Synthesis --> DB[(SQLite now / PostgreSQL later)]
  DB --> Rank[Explainable ranking]
  Rank --> API[FastAPI]
  API --> App[Expo mobile client]
  AgentReach[Agent-Reach optional capability layer] -. discovery/read fallback .-> Adapter
```

## Modules

- `backend/sources`: source contracts, registry, RSS adapter and bounded HTML article extraction. Agent-Reach is a documented future boundary only; no Agent-Reach module is imported or installed in this slice.
- `backend/ingestion`: fetch, canonicalize, hash, article coverage persistence and orchestration.
- `backend/ai`: structured enrichment contracts, OpenAI-compatible provider adapter and heuristic fallback.
- `backend/stories`: claim-aware matching, Standalone/Developing classification, Story creation/update and meaningful timeline events.
- `backend/ranking`: importance, freshness, source diversity and velocity.
- `backend/api`: feed, Story, search and source endpoints.
- `backend/db`: SQLite connection, migrations and repositories.
- `mobile`: Expo client; no business rules duplicated beyond display formatting.

## Trust boundaries

External feeds and webpages are untrusted input. They are parsed with size/time limits, normalized, stored as evidence and never treated as executable content. Provider keys stay server-side. Client source links are external navigation only.

## Failure modes

- Source timeout or malformed feed: record failure, retain prior content, retry with backoff.
- Article page unavailable: retain RSS evidence and mark `RSS_ONLY`, `BLOCKED` or `FAILED`; never claim fulltext was obtained.
- Duplicate item: no-op by canonical URL/content hash.
- AI invalid output: reject, log redacted schema error, use deterministic fallback.
- Uncertain match: create a separate Story.
- Database migration failure: stop startup rather than mutate schema implicitly.

## Threat model

Assets are provider keys, local database integrity, source attribution and user trust. Main risks are SSRF through arbitrary source URLs, malicious feed content, secret leakage, prompt injection, over-collection of article text and false Story merges. Mitigations: registry-only ingestion in production, public HTTP URL validation, response limits, no secret logging, structured validation, source links, conservative thresholds and retention of evidence metadata. Residual risk: external pages and source availability change over time.

## Related

[[PROJECT]] · [[PRODUCT]] · [[DATA_MODEL]] · [[INGESTION]] · [[AI_PIPELINE]] · [[STORY_ENGINE]] · [[RANKING]] · [[DECISIONS]] · [[CODE_MAP]]
