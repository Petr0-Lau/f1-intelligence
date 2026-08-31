# Open Issues

## Unverified product evidence

External user research, retention, willingness to pay and production operating cost are not available. This does not block a personal/early-user V1, but it blocks any claim of product-market fit or commercial readiness.

## Agent-Reach runtime

The current machine has Python 3.9.6 while Agent-Reach 1.5.0 requires Python >=3.10. The CLI is not installed. Install only when a V1 source actually needs its capability layer and a compatible isolated runtime is approved.

## Infrastructure

PostgreSQL, pgvector, Redis and Docker are not available. SQLite is the local V1 runtime; deployment-scale validation remains open.

## AI provider

The server-side OpenAI-compatible provider adapter is implemented and covered by a local HTTP contract test. MiniMax `MiniMax-M3` is configured in the ignored local `.env`; one real call and one single-item ingestion have returned `provider_status=live`. Full-feed live quality, cost, rate limits, retry behavior under provider throttling and production operations remain unverified. Normal ingestion enriches only new Content.

## Editorial Provider quality

The fact-pack-first staged interface, source-bound extraction and fail-closed audits are implemented and locally tested. Multi-source research currently means independently supplied feed records; external search is not automatically called by the Provider. Structural similarity is conservative and blocks when source structure is unavailable. No claim is made that a live MiniMax-generated article has passed human editorial review.

## Fallback editorial quality

The deterministic translator can produce accurate but generic Chinese titles when the source title lacks a supported pattern. The 72-title matching fixture meets the V1 size gate, but a live structured translation provider and broader reviewed translation set remain open for higher editorial quality.

## Story matcher baseline

The 36-case fixture evaluates 36/36 within reviewed label sets, including explicit ambiguity allowances. False-merge safety remains preferred over recall. The final real sample had no contradiction-labelled pair, so contradiction handling is covered by a focused synthetic regression rather than live evidence. Some closely related reports remain conservatively split, and generic Chinese fallback titles remain an editorial ceiling.

## Story body and article extraction

The body pipeline is implemented with bounded public-page extraction and explicit `AVAILABLE`/`RSS_ONLY`/`BLOCKED`/`FAILED` states. RSS-only bodies are intentionally limited and not claimed to be complete articles. Full-text coverage across all registry sources, retention/licensing approval, and human review of live generated bodies remain unverified.

## Fetch cadence

The current ingest endpoint is caller-triggered and checks all enabled sources. There is no active scheduler or per-source interval enforcement, so automatic cadence and backoff policy remain open until deployment needs justify them.

## Related

[[PROJECT]] · [[V1_ACCEPTANCE]] · [[ROADMAP]] · [[SOURCE_AUTHORING]] · [[AI_PIPELINE]] · [[STORY_ENGINE]] · [[OPERATIONS]] · [[DEVLOG]]
