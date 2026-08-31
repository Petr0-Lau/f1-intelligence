# F1 Intelligence

## Purpose

一个面向中文 F1 用户的新闻情报聚合 App。产品核心不是展示更多 Article，而是把重复的 Source Content 组织成可持续更新的 Story，让用户一次理解事件、确认状态、来源和后续变化。

## Current state

- Status: Gates 0–5 passed; local V1 acceptance evidence collected, with live provider/device/production claims intentionally open.
- Repository: initially empty Git repository; no prior product code or existing Obsidian vault was found.
- Knowledge base: this repository root is the single Obsidian vault; `.obsidian/` contains shared vault settings while personal workspace state is ignored.
- Current runtime evidence: Python 3.9.6 with FastAPI, Pydantic, feedparser, Uvicorn and pytest available; Node.js 24.16.0 and npm 11.13.0 available; PostgreSQL, Redis, Docker and Agent-Reach CLI unavailable.
- Story model update (2026-08-28): Stories now persist `title_zh`, `summary_zh`, `body_zh`, `story_type` and body coverage/provider metadata; new Stories are Standalone and meaningful later events alone enable Developing timelines. New Content attempts bounded linked-page extraction with explicit full-text status.

## Latest local acceptance evidence

- Final three-pass real run: 30 healthy RSS sources, 941 Content items, 779 Stories, 857 claims and 797 timeline events.
- Pass one created 779 Stories; passes two and three created zero new Content.
- The 36-case / 72-title matcher fixture evaluates 36/36 within its reviewed label sets.
- Twenty multi-source Stories were manually inspected; original links and timeline entries were present, with no broad-roundup-to-narrow Story mix in the inspected set.

## Navigation

### Product

[[PRODUCT]] · [[V1_SCOPE]] · [[USER_EXPERIENCE]]

### Architecture and decisions

[[ARCHITECTURE]] · [[DATA_MODEL]] · [[INGESTION]] · [[STORY_ENGINE]] · [[AI_PIPELINE]] · [[RANKING]] · [[DECISIONS]]

### Sources

[[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[AGENT_REACH]]

### Engineering

[[TECH_STACK]] · [[CODE_MAP]] · [[API]] · [[OPERATIONS]] · [[TESTING]]

### Delivery and evidence

[[ROADMAP]] · [[V1_ACCEPTANCE]] · [[DEVLOG]] · [[OPEN_ISSUES]]

### Repository rules

[[README]] · [[AGENTS]]

## Gate ledger

### Gate 0 — Repository and operating context: PASSED

Evidence: empty Git repository audit, runtime checks, package import checks, no pre-existing Vault found during discovery, Agent-Reach not installed. The current project Vault is this repository root.

### Gate 1 — Problem and evidence: PASSED

The user's explicit product brief is confirmed as the problem/target for this build. External user demand, retention and willingness to pay are unverified; V1 is treated as a personal/early-user product, not as validated product-market fit.

### Gate 2 — PRD and commercial model: PASSED

V1 scope, non-goals and behavior-level acceptance are documented in [[V1_SCOPE]] and [[V1_ACCEPTANCE]]. Monetization is not applicable to this release because subscriptions and advertisements are explicit non-goals.

### Gate 3 — Architecture and threat model: PASSED

See [[ARCHITECTURE]] and [[DECISIONS]]. Agent-Reach remains an optional capability adapter, not a business dependency; local-first infrastructure is explicit and reversible.

### Gate 4 — Project rules: PASSED

See repository `AGENTS.md`.

### Gate 5 — Task breakdown and release plan: PASSED

See [[ROADMAP]] and [[V1_ACCEPTANCE]]. The user's explicit request authorizes implementation within these boundaries; production deployment and external credential changes remain separate approval points.

## Related

[[README]] · [[AGENTS]] · [[PRODUCT]] · [[ARCHITECTURE]] · [[SOURCE_AUTHORING]] · [[CODE_MAP]] · [[V1_ACCEPTANCE]] · [[OPEN_ISSUES]]
