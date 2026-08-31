# X Reader

## Architecture

`backend/sources/x_reader.py` is the only X provider boundary used by ingestion:

```text
X List or handles
       ↓
XReaderRouter
       ↓
TwikitXReader (primary)
       ↓ after bounded retries and failure threshold
AgentReachXReader → existing twitter CLI (fallback)
       ↓
RawContent → tweet_id dedup → existing Story/AI pipeline
```

Twikit is pinned to `2.3.1` in `requirements.txt`. It uses X Web GraphQL through Twikit and does not require an X Developer API key. The project does not call Twikit `login`; it only loads an existing session.

## Session configuration

Preferred configuration is a Twikit cookie file:

```dotenv
X_COOKIES_PATH=/secure/path/x-cookies.json
```

The file may be the Twikit JSON object or a Cookie-Editor JSON list. Protect it:

```bash
chmod 600 /secure/path/x-cookies.json
```

Alternatively, set `X_AUTH_TOKEN` and `X_CT0` in a server-only protected environment. The reader also reuses the existing Agent-Reach credential store when those values are absent, without logging or copying the values. Do not put cookies or tokens in Git, README files, SQLite, or logs.

The reader never performs automatic username/password login. If the session expires, Twikit becomes unhealthy and the router uses Agent-Reach until the cooldown health check succeeds.

## List and polling

Set `X_LIST_ID` to use one curated List. If it is empty, `F1_X_HANDLES` enables the existing account allowlist. When a List is configured, `F1_X_HANDLES` is retained as its fallback account set; it is also required if Agent-Reach must service a List outage.

`X_POLL_INTERVAL_SECONDS` controls scheduler wake-up and defaults to 10 seconds. `F1_X_FETCH_INTERVAL_SECONDS` controls the interval of each configured X source. Keep account polling conservative; one 10-second List read is not equivalent to polling dozens of accounts every 10 seconds.

## Provider switching

```dotenv
X_PRIMARY_FAILURE_THRESHOLD=3
X_PRIMARY_COOLDOWN_SECONDS=300
X_PRIMARY_RETRIES=1
X_RETRY_BASE_SECONDS=0.5
X_TIMEOUT_SECONDS=30
```

Twikit receives one bounded retry with exponential delay and jitter by default. After the configured consecutive failure threshold, the router switches to Agent-Reach. After cooldown, it health-checks Twikit and switches back only after a successful read. A single transient failure does not permanently disable Twikit.

Inspect the current state with:

```bash
curl -fsS http://127.0.0.1:8765/api/health | python3 -m json.tool
journalctl --user -u f1-intelligence.service -n 100 --no-pager
```

Look for `[x-reader] provider=twikit status=ok`, `primary unhealthy, switching to agent-reach`, and `twikit health restored, switching primary back`.

## Manual test

Run one ingestion pass without paid AI enrichment:

```bash
curl -fsS -X POST 'http://127.0.0.1:8765/api/ingest?use_ai=false'
```

For a direct provider smoke test, run the same command after checking `x_reader` in `/api/health`; the response reports `new_tweets` and `duplicate_tweets`. The normalized records include `tweet_id`, author, text, timestamp, URL, media and provider metadata, while business logic consumes only `RawContent`.

## Common failures

- `session_missing` / `insecure_session`: configure a valid server-only session and mode 600 permissions.
- `unauthorized`: the X session expired or is not accepted; refresh it manually and restart only if needed.
- `rate_limit`: keep the List/account interval conservative and wait for cooldown.
- `graphql_error` / `parse_error`: Twikit or X Web GraphQL changed; pin the tested version and inspect the redacted provider code in logs.
- `fallback_failed`: verify the existing `twitter` command, Agent-Reach configuration, proxy and credentials independently.
