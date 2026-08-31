# F1 Intelligence

F1 Intelligence is a Story-first F1 news intelligence app: it collects verified source feeds, normalizes and deduplicates Content, conservatively groups reports into Stories, and exposes a mobile reading surface.

## Run the backend

```bash
python3 -m pytest -q
python3 -m uvicorn backend.main:app --reload --port 8765
```

## Configure an AI provider

The backend supports an OpenAI-compatible Chat Completions endpoint. Copy `.env.example` to `.env`, fill in the key and endpoint, then export it before starting Uvicorn:

```bash
cp .env.example .env
# edit .env: AI_PROVIDER_API_KEY, AI_PROVIDER_BASE_URL and AI_PROVIDER_MODEL
set -a; source .env; set +a
python3 -m uvicorn backend.main:app --reload --port 8765
```

`AI_PROVIDER_API_KEY` is server-only and is never sent to the mobile app or stored in SQLite. With no key, the app uses the deterministic heuristic; with a configured endpoint, new Content uses the live provider; invalid or unavailable provider output is validated and falls back explicitly.

The current local configuration uses MiniMax `MiniMax-M3`:

```dotenv
AI_PROVIDER=openai_compatible
AI_PROVIDER_BASE_URL=https://api.minimaxi.com/v1
AI_PROVIDER_MODEL=MiniMax-M3
AI_PROVIDER_JSON_MODE=false
AI_PROVIDER_REASONING_SPLIT=true
AI_PROVIDER_MAX_COMPLETION_TOKENS=2048
```

Keep the API key only in the ignored local `.env`; do not place it in this README, the mobile app or source control.

For editorial drafting, use `NewsAIProvider` from `backend.ai.provider`. Its staged path is fact extraction, claim classification, supplied-source research, independent angle/outline, structured composition and fail-closed attribution/certainty/similarity audits. The writer receives structured facts, not raw source articles. The existing `enrich()` function remains the Story-ingestion compatibility path.

The backend runs an ingestion scheduler on startup. It wakes every 10 seconds by default (the smaller of `F1_RSS_SCHEDULER_POLL_SECONDS` and `X_POLL_INTERVAL_SECONDS`) and respects each source's configured `fetch_interval_seconds`. The default scheduled mode uses `use_ai=false` so new RSS evidence is not held behind paid AI calls. Configure `F1_RSS_SCHEDULER_ENABLED`, `F1_RSS_SCHEDULER_POLL_SECONDS`, `X_POLL_INTERVAL_SECONDS` and `F1_RSS_SCHEDULER_USE_AI` in the server environment when needed.

Optional X collection uses `TwikitXReader` first and the existing Agent-Reach-supported `twitter-cli` route as fallback. Set `X_LIST_ID` for one curated List, or set `F1_X_HANDLES` for account timelines. The server must have Python 3.10+, Twikit, the existing `twitter` command, and server-only X credentials. The adapter stores normalized post metadata, deduplicates by `tweet_id` and passes new posts through the existing ingestion/Story pipeline; it does not create a second AI agent. See [`docs/x-reader.md`](docs/x-reader.md).

To link X on the server, export the Cookie-Editor values and run `agent-reach configure twitter-cookies --stdin` in the server shell. The adapter reads that configuration in read-only mode for the `twitter` child process; it never returns or logs the credentials. Keep the X account dedicated to collection because cookie-based automation can trigger platform restrictions.

Trigger a real full RSS ingest manually when needed:

```bash
curl -X POST "http://127.0.0.1:8765/api/ingest?use_ai=false"
```

`use_ai=false` is the recommended bulk refresh mode. It fetches new RSS evidence, attempts bounded extraction of each newly discovered linked page, creates/updates Stories and persists an explicitly labeled body. The editorial-draft endpoint remains available for a review draft with the staged AI audit path. Existing Content is not re-fetched by a normal pass.

Generate a review-only fact-pack-first draft for a Story (this can call MiniMax when `.env` is loaded):

```bash
curl -X POST "http://127.0.0.1:8765/api/stories/STORY_ID/editorial-draft?supporting_limit=4"
```

The endpoint stores the structured draft and audit, never the full raw article. A failed audit remains reviewable but cannot pass the publication gate.

## Model Test Lab

Open `http://127.0.0.1:8765/model-test` after starting the backend to compare multiple OpenAI-compatible providers on one RSS article. The lab fetches the selected RSS item, reads its linked full article, sends the article and editable analysis requirements to each selected profile, then shows structured analysis, plain Chinese translation, independent rewrite and RSS/body/model timings. It is an evaluation surface only: it does not write to SQLite or publish.

Configure separate provider keys on the server with one ignored environment variable:

```dotenv
MODEL_TEST_PROVIDERS_JSON='[{"id":"openai","name":"OpenAI","provider":"openai-compatible","api_key":"$OPENAI_TEST_KEY","base_url":"https://api.openai.com/v1","model":"gpt-4o-mini"},{"id":"minimax","name":"MiniMax","provider":"minimax","api_key":"$MINIMAX_TEST_KEY","base_url":"https://api.minimaxi.com/v1","model":"MiniMax-M3","json_mode":false,"reasoning_split":true}]'
```

The example above is a shell template: replace the two values before exporting it; do not commit the keys. The browser never receives API keys. RSS and linked article URLs are restricted to public HTTP(S) hosts to reduce SSRF risk. A provider error remains visible instead of being replaced by a heuristic fallback. The test body limit is 24,000 characters; longer articles stop before model calls instead of producing a misleading partial translation.

## Run the client

```bash
cd mobile
npm install
npm run web
```

The client expects the backend at `http://127.0.0.1:8765/api` by default. Set `EXPO_PUBLIC_API_URL` for another local endpoint.

## Project knowledge base

The repository root is the project’s single Obsidian Vault. Open the repository folder in Obsidian and start at [[PROJECT]]. Durable product, architecture, source, decision and development records live in the numbered folders. [[SOURCE_AUTHORING]] is the entry point for adding a news source; [[CODE_MAP]] maps those documents to the implementation.

## Evidence boundary

The current local slice has been exercised against 30 live RSS feeds and 941 real feed items. The final three-pass run created 779 Stories; passes two and three inserted zero new Content. The Story body/type update is covered by local fixture tests and a migration/backfill check. MiniMax `MiniMax-M3` is configured locally, and one real provider call plus one single-item ingestion have been verified with `provider_status=live`; a full 30-source run with paid live enrichment or live linked-page coverage has not been claimed. iOS/Android device validation, production infrastructure, live AI editorial quality/cost, source retention/licensing and product-market evidence are not claimed.

## Related

[[PROJECT]] · [[V1_SCOPE]] · [[ARCHITECTURE]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[CODE_MAP]] · [[OPERATIONS]]
