# Ingestion

## Adapter order

`official API/feed → RSS/Atom → XReader (Twikit → Agent-Reach) → ordinary webpage → browser extraction`.

RSS/Atom uses `feedparser`. Optional X sources use `backend/sources/x_reader.py`; Twikit is the primary reader and the existing Agent-Reach-supported `twitter-cli` route remains the fallback. Both return the same internal `RawContent` contract.

## Pipeline

1. FastAPI startup starts the in-process RSS scheduler. It checks enabled sources every `F1_RSS_SCHEDULER_POLL_SECONDS` seconds and fetches each source only when its `fetch_interval_seconds` is due.
2. Fetch RSS/Atom or configured X List/account posts with bounded timeout and retry.
3. Parse title, link, content, author and published time into `RawContent`.
4. Canonicalize tracking parameters and normalize whitespace/HTML.
5. Hash normalized content. X content is first checked by `tweet_id`; the canonical URL/hash rules remain for other sources.
6. For RSS URLs, attempt bounded HTML article extraction. X posts use the returned post text as the source body and do not re-fetch `x.com` as an article.
7. Record `content_fulltext_status`: `AVAILABLE`, `RSS_ONLY`, `BLOCKED` or `FAILED`.
8. Enrich only new Content, match it to a Story, then refresh the affected Story body once per ingest pass.
9. Retry source transport failures and write source health metrics.

The scheduler defaults to `F1_RSS_SCHEDULER_USE_AI=false` so RSS discovery and evidence collection are not blocked by paid AI calls. Set it to `true` only when the server has a single controlled worker and the added latency/cost is intended. The SQLite-backed scheduler should run in one backend process; use `F1_RSS_SCHEDULER_ENABLED=false` in any additional API process.

Set `F1_X_HANDLES` to enable X account sources. Set `X_LIST_ID` to use one curated X List; the configured handles remain the Agent-Reach fallback for that List. Keep X session values in server-only environment variables or a mode-600 cookie file. `X_PROXY`/`TWITTER_PROXY` route X requests through the configured proxy. `X_POLL_INTERVAL_SECONDS` controls scheduler wake-up; `F1_X_FETCH_INTERVAL_SECONDS` controls each X source, and `F1_X_MAX_RESULTS` bounds each read.

## Copyright boundary

The RSS excerpt remains the discovery/evidence field. A cleaned source body may be stored locally for fact extraction when available, but it is not returned as a full article to the client or copied into `editorial_drafts`. The client shows generated Story text, source excerpts and the original link. Licensing and fulltext extraction quality remain unverified.

## Related

[[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[AGENT_REACH]] · [[ARCHITECTURE]] · [[DATA_MODEL]] · [[OPERATIONS]] · [[CODE_MAP]]
