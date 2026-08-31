# Testing

## Required checks

- Python compile/import check.
- API health, feed empty/error/retry behavior.
- URL canonicalization and content-hash deduplication.
- Structured output validation and fallback.
- Ranking with fixed timestamps.
- Story matching dataset of 50–100 real or licensed F1 snippets before final acceptance.
- Manual review of at least 20 real Stories for merge errors, translation, terminology, title, timeline, source attribution and ranking.
- Standalone/developing Story body, full-text status, timeline significance and no-empty-timeline behavior.

## Dataset labels

`SAME_STORY`, `NEW_DEVELOPMENT`, `RELATED`, `CONTRADICTING`, `UNRELATED`, including translated reposts, stale updates, same keywords/different events and official confirmations.

Fixtures must not contain secrets. Public source URLs and short evidence excerpts are preferred over copied full articles.

The current committed fixture is `tests/fixtures/story_matching.json` with 36 manually reviewed cases / 72 live-feed title observations. The executable evaluator passes 36/36 within the reviewed label sets; two title-only pairs explicitly allow `RELATED_STORY` because publication order and claim context are absent. A focused synthetic contradiction regression exists, while the final real sample produced no contradiction-labelled pair. This is local V1 evidence, not a claim of production accuracy.

Final real-data evidence on 2026-08-26: 30 sources, 941 Content items, 779 Stories, 857 claims and 797 timeline events; the second and third ingest passes inserted zero new Content, and all 30 source health records were healthy at completion. Twenty multi-source Stories were manually inspected.

The current body-flow tests cover HTML article extraction, RSS-only fallback labeling, ingestion persistence, a new Story without a timeline, and a meaningful later update that upgrades a Story to Developing. The migration/backfill check also verifies that existing rows receive body metadata and that no legacy body remains blank. These are local fixture/database checks; live linked-page coverage and human review of generated Chinese body quality remain open.

## Related

[[V1_ACCEPTANCE]] · [[CODE_MAP]] · [[STORY_ENGINE]] · [[AI_PIPELINE]] · [[RANKING]] · [[OPERATIONS]] · [[ROADMAP]]
