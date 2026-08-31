# V1 Scope

## In scope

- Today feed with `Top Stories`, `Developing`, and `Latest`.
- Latest feed sorted by update time.
- Story detail with title, summary, complete available body, status, source coverage, optional timeline, entities and sources.
- Basic Story, driver, team and entity search.
- Source registry for 20–40 verified F1 sources, beginning with RSS and official feeds.
- Real RSS ingestion, URL/content deduplication, normalization and retry/logging.
- Structured relevance, category, entity and claim extraction with a deterministic fallback and optional live model adapter.
- Conservative Story matching: same story, new development, related, contradicting or unrelated.
- Chinese title/summary/body fields while preserving original and normalized English data.
- Standalone and Developing Story types; timelines are enabled only for meaningful event changes.
- New-content article extraction with explicit `AVAILABLE`, `RSS_ONLY`, `BLOCKED` and `FAILED` coverage states.
- No-login reading experience.

## Out of scope

All non-goals in [[PRODUCT]], including accounts, social interactions, monetization, live timing, full race hub, and automatic broad web crawling.

## Acceptance boundary

V1 is acceptable only when the end-to-end pipeline has run on real F1 sources, the client shows real generated Stories, original links work, and 20 Stories pass manual review. A build or local fixture alone is insufficient evidence.

## Related

[[PROJECT]] · [[PRODUCT]] · [[USER_EXPERIENCE]] · [[ARCHITECTURE]] · [[SOURCE_REGISTRY]] · [[V1_ACCEPTANCE]] · [[ROADMAP]]
