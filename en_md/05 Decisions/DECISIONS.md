# Decisions

## ADR-001 — Modular monolith

Date: 2026-08-26  
Status: accepted for V1  
Context: the repository is empty and the core risk is Story correctness, not service scaling.  
Decision: keep API, ingestion, AI, Story and ranking modules in one backend project.  
Reason: smallest testable boundary and easiest local debugging.  
Consequences: one process is simpler; horizontal scaling is deferred.

## ADR-002 — SQLite first, PostgreSQL later

Date: 2026-08-26  
Status: accepted for local V1 slice  
Context: PostgreSQL, Docker and Redis are unavailable in the audited environment.  
Decision: use migration-backed SQLite now while keeping repository interfaces and schema relational.  
Reason: produce a real runnable pipeline without fabricating an infrastructure validation.  
Consequences: no production-scale concurrency or pgvector search claim; migrate when deployment/volume requires it.

## ADR-003 — RSS before Agent-Reach/browser

Date: 2026-08-26  
Status: accepted  
Context: Agent-Reach 1.5.0 is a capability/router layer and RSS is structured, stable and available without cookies.  
Decision: use direct RSS adapter as the primary V1 source path; isolate optional Agent-Reach/web fallback behind the same contract.  
Reason: lower fragility, lower legal/auth risk and easier deterministic tests.  
Consequences: social discovery is deferred; source registry must carry provenance.

## ADR-004 — Conservative Story matching

Date: 2026-08-26  
Status: accepted  
Decision: entity/claim/time candidates plus deterministic scoring first; uncertain matches create separate Stories.  
Reason: false merges damage user trust more than duplicate cards.  
Consequences: fixture evaluation matters more than a single similarity threshold.

## ADR-005 — OpenAI-compatible provider with explicit fallback

Date: 2026-08-26  
Status: accepted for V1 implementation  
Context: the provider vendor was not specified, while the application needs a real server-side AI path without coupling core code to one vendor.  
Decision: use a configurable OpenAI-compatible Chat Completions adapter with server-only environment variables, Pydantic validation and deterministic fallback.  
Consequences: OpenAI-compatible providers can be selected by endpoint/model. The current local selection is MiniMax `MiniMax-M3`; one real request and one single-item ingestion are verified, while full-feed quality, cost, rate limits and production operations remain unverified.

## ADR-006 — Fact-pack-first editorial generation with a fail-closed publish gate

Date: 2026-08-27  
Status: accepted for the editorial Provider layer  
Context: translating or paraphrasing a single external article does not create independent reporting and makes attribution, certainty and similarity review difficult.  
Decision: separate extraction, claim classification, multi-source research, angle, outline, composition and post-write audits. The writer receives structured evidence only; publication requires attribution, certainty and lexical/structural similarity checks to pass.  
Reason: preserve source provenance and uncertainty while making the product useful for personal editorial research without implementing a copyright-evasion rewrite path.  
Consequences: a draft can be returned for review while `ready_to_publish=false`; missing research, missing structure evidence, unsupported claims or excessive overlap block publication. Full live-provider editorial quality and external legal review remain unverified.

## ADR-007 — Story body is the current synthesized state; timeline is selective history

Date: 2026-08-28  
Status: accepted for the Story model update  
Context: treating every feed item as a timeline event made ordinary interviews and comments look like developing news, while summary-only cards were not useful as readable Stories.  
Decision: every Story stores a Chinese title, summary and independently composed body. New Stories start as `STANDALONE`; only a meaningful later event upgrades them to `DEVELOPING` and enables a timeline. Reposts or commentary without a new event remain source evidence without a timeline event. Full-text extraction is attempted for new Content, but RSS-only or blocked pages remain explicitly limited.  
Reason: keep the user-facing object readable while preserving historical event changes and source uncertainty.  
Consequences: body refreshes cost more than enrichment alone; provider quality, source retention/licensing and interval scheduling remain operationally open.

## Related

[[PROJECT]] · [[ARCHITECTURE]] · [[SOURCE_STRATEGY]] · [[AGENT_REACH]] · [[AI_PIPELINE]] · [[TECH_STACK]] · [[ROADMAP]] · [[OPEN_ISSUES]]
