# Operations

## Local commands

```bash
python3 -m pytest -q
python3 -m uvicorn backend.main:app --reload
```

The backend starts the RSS scheduler by default. It uses the interval stored for each enabled source; the scheduler wake-up is controlled by `F1_RSS_SCHEDULER_POLL_SECONDS` and defaults to 15 seconds. The current registry is configured for faster official/media sources and slower long-tail sources.

Production environment switches:

```dotenv
F1_RSS_SCHEDULER_ENABLED=true
F1_RSS_SCHEDULER_POLL_SECONDS=15
F1_RSS_SCHEDULER_USE_AI=false
F1_DB_PATH=/persistent/path/f1.db
X_POLL_INTERVAL_SECONDS=10
X_PRIMARY_FAILURE_THRESHOLD=3
X_PRIMARY_COOLDOWN_SECONDS=300
X_PRIMARY_RETRIES=1
X_TIMEOUT_SECONDS=30
X_COOKIES_PATH=/secure/path/x-cookies.json
X_LIST_ID=
F1_X_FETCH_INTERVAL_SECONDS=120
F1_X_MAX_RESULTS=20
```

Keep one backend process with the scheduler enabled while using SQLite. If API workers are scaled out, enable the scheduler in only one process or move ingestion to a shared worker/queue.

## Signals

Track fetch count, source success/failure, non-F1 count, new/existing Story count, new developments, match failures, full-text status (`AVAILABLE`/`RSS_ONLY`/`BLOCKED`/`FAILED`), body coverage, AI calls, tokens/cost when a live provider is enabled, and API errors.

The current `POST /api/ingest` remains an explicit full fetch trigger. The startup scheduler uses the same ingestion path with per-source due checks and only attempts linked-page extraction for newly inserted Content. Reprocessing old Content is intentionally separate.

X provider state is included in `GET /api/health` under `x_reader`. It reports the active provider, primary/fallback health, last poll/success, latency, received/new/duplicate tweet counts, failure count and fallback count. See [`docs/x-reader.md`](../docs/x-reader.md) for the provider and cookie procedure.

## Secrets and data

Provider keys are server-only environment variables. Cookies are never required for the first source set. SQLite data is local and ignored by Git. Backups and restore will be added before any production deployment; no production deployment is claimed in V1 development.

Full text is cleaned from public linked pages and stored locally only when extraction succeeds. Retention, source terms/licensing and production backup policy are not yet approved; this is an operational/legal boundary, not proof that every source permits local storage.

## Related

[[API]] · [[SOURCE_AUTHORING]] · [[SOURCE_REGISTRY]] · [[TECH_STACK]] · [[TESTING]] · [[CODE_MAP]] · [[OPEN_ISSUES]]
