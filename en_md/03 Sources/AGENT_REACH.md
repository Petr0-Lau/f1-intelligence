# Agent-Reach

## Current research snapshot

- Version verified from the current `main` `pyproject.toml`: `1.5.0` on 2026-08-26.
- Python requirement is `>=3.10`; this machine currently exposes Python 3.9.6, so the CLI is not installed here.
- Agent-Reach describes itself as an installer/router/health-check capability layer. Callers use upstream tools directly; it is not a database, queue, business-logic layer or content SDK.
- Zero-configuration candidates include web via Jina Reader, YouTube via yt-dlp, RSS via feedparser, GitHub, V2EX and basic Bilibili. Web search uses Exa via mcporter. Twitter/X and Reddit require explicit login/cookie paths; they are not assumed in V1.

## Relevant implementation facts

- RSS channel checks for feedparser availability; it does not own our Content model.
- Web channel reads public URLs through Jina Reader with a 5 MiB response cap and anti-bot-page detection.
- Twitter selects among `twitter-cli`, OpenCLI and legacy bird, with credentials isolated from the parent environment.
- Reddit has no zero-config path and checks OpenCLI/rdt-cli login state without auto-refreshing browser cookies.
- YouTube probes yt-dlp and a JavaScript runtime before declaring full readiness.

## Project integration

The X adapter is now implemented at `backend/sources/agent_reach.py`. It invokes the installed `twitter` CLI route as a bounded child process, validates its JSON envelope, and returns the internal `RawContent` contract. When present, it reads the Agent-Reach config in read-only mode and passes the two X credentials only to that child process; core ingestion does not import Agent-Reach internals or parse `doctor` output as content. X sources remain disabled unless `F1_X_HANDLES` is configured.

The adapter currently supports account timelines (`twitter user-posts`) rather than unrestricted search. This is intentional: a curated account allowlist is more predictable for F1 news and safer for rate limits. Add search only after a measured need and an explicit source policy.

The project machine still has Python 3.9.6 and no installed `agent-reach`/`twitter` command. The server runtime must provide Python 3.10+ and install the upstream route before X collection can be live.

For V1, use RSS/official feeds first. Do not install optional cookie/browser channels without an explicit source need and authorization. Never put cookies or tokens in Git or test fixtures.

## Primary references

- https://github.com/Panniantong/Agent-Reach
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/pyproject.toml
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/llms.txt
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/rss.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/web.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/twitter.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/reddit.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/youtube.py

## Related

[[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[INGESTION]] · [[DECISIONS]] · [[OPEN_ISSUES]] · [[CODE_MAP]]
