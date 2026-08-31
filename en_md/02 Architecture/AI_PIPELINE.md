# AI Pipeline

## Editorial boundary

The product does not implement `source article → translation/paraphrase → publish`.
The source is evidence, not a writing template. The editorial path is:

`Source → Fact Extraction → Claim Classification → Multi-source Research → Fact Pack → Independent Angle → Independent Outline → Original Composition → Attribution Check → Certainty Audit → Similarity/Structure Audit → Publish Gate`.

The writer receives only structured facts, research notes, the editorial angle and the independent outline. It does not receive the raw source body. Raw source text is allowed only in the extractor and in the post-write similarity audit.

For a Story article, the pipeline is applied to the primary Content and a bounded set of supporting Content. The result is a complete Chinese `title_zh` / `summary_zh` / `body_zh` record. `body_zh` is the current state of the Story, while a Developing Story's timeline remains the historical change log. A Standalone Story does not get an empty or invented timeline.

## Staged provider interface

`backend/ai/provider.py` exposes `NewsAIProvider` with these stages:

- `extractFacts` creates source-bound `FactPack` records for confirmed facts, reported claims, exclusive claims, quotes, entities, dates, numbers, uncertainties and open questions.
- `classifyClaims` separates `CONFIRMED_FACT`, `REPORTED_CLAIM`, `EXCLUSIVE_CLAIM`, `ANALYSIS` and `INFERENCE`.
- `enrichWithResearch` merges facts from independently supplied sources. It does not pretend that a single feed item is multi-source research.
- `createEditorialAngle` and `createIndependentOutline` produce `core_question`, reader value, main takeaway and a source-order-independent outline.
- `writeArticle` composes a structured `ArticleDraft`; every paragraph carries `fact_ids`, `source_ids` and its certainty level.
- `verifyAttribution`, `auditCertainty` and `auditSimilarity` run before publication. `publishArticle` raises `PublishBlockedError` if the final audit is not ready.

Story-specific orchestration also records relationship and body evidence: extraction status is `AVAILABLE`, `RSS_ONLY`, `BLOCKED` or `FAILED`; body coverage is `FULLTEXT`, `MIXED` or `RSS_ONLY`. Without usable full text, the system keeps an explicitly limited evidence-bounded body and never presents an RSS excerpt as a complete article.

## Output contract

Every job returns a validated Pydantic model with `schema_version`, `model`, `prompt_version`, `generated_at` and typed fields. Invalid JSON is rejected; no regex parsing of prose is allowed.

The exact staged output contracts are Pydantic models in `backend/ai/schemas.py`. Every stage artifact carries `schema_version`, `model`, `prompt_version`, `generated_at` and `provider_status`. Invalid JSON or invalid Pydantic output never becomes a live artifact.

## Existing Story enrichment

The existing `enrich(raw, source_tier)` function remains as a compatibility path for RSS ingestion and Story matching. It produces the smaller `Enrichment` contract used by the current database schema; it is not the article-writing path.

The Story path is therefore `Content → Enrichment → conservative match → relationship/type decision → body synthesis → optional timeline event`. A new Story is `STANDALONE`; only a meaningful later event upgrades it to `DEVELOPING` and enables its timeline.

## Model strategy

Rules and hashes run first. The local heuristic provider is deterministic and always available for development and offline operation. `backend/ai/provider.py` adds a server-only OpenAI-compatible Chat Completions adapter. `provider_status=live` is written only after a response passes JSON and Pydantic validation; `provider_status=heuristic` means no provider is configured, and `provider_status=fallback` means a configured provider failed validation or transport. The current local provider configuration is MiniMax `MiniMax-M3`; it disables JSON mode because the current MiniMax contract used here does not document that OpenAI parameter, and enables `reasoning_split`.

## Fallback and retry

Malformed or unavailable live output falls back to the deterministic extractor and records `provider_status=fallback`. Requests include a bounded completion-token limit; retries are bounded and only for transient transport/HTTP 429/5xx failures. Logs include provider/model/status metadata, never API keys, response bodies or full third-party articles. Only new Content is enriched during normal ingestion; existing Content requires a separately approved reprocessing operation. A provider failure may produce an explicitly marked fallback artifact, but fallback status is never presented as live AI.

## Terminology

Keep original English, normalized English and Chinese output. The first dictionary covers undercut, overcut, dirty air, floor, front wing, porpoising, lift and coast, parc fermé, drivers, teams and circuits.

## Related

[[ARCHITECTURE]] · [[DATA_MODEL]] · [[STORY_ENGINE]] · [[PRODUCT]] · [[DECISIONS]] · [[TESTING]] · [[CODE_MAP]] · [[OPEN_ISSUES]]
