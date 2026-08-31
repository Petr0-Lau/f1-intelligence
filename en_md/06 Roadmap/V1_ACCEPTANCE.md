# V1 Acceptance

## Status

Local V1 acceptance: **PASSED with explicit evidence boundaries** on 2026-08-26.

| Requirement | Evidence | Result |
| --- | --- | --- |
| Real multi-source fetch | 30 live RSS sources; final run fetched 941 items; all 30 source health records healthy | PASS |
| Normalize and deduplicate | Source-scoped canonical URL/content hash; passes two and three inserted zero new Content | PASS |
| Structured enrichment/fallback | Validated Pydantic enrichment, claims, entities, Chinese fields; `provider_status=heuristic` | PASS |
| Story and timeline behavior | 779 Stories, 60 same-story associations, 18 new developments, 797 timeline events | PASS |
| Story body and type behavior | New Stories default to Standalone; meaningful updates enable Developing/timeline; body and full-text coverage are persisted | PASS locally; live article coverage remains open |
| Fixture evaluation | 36 cases / 72 live-feed title observations; executable evaluator 36/36 within reviewed labels | PASS |
| Mobile/API flows | Today, Latest, Developing, Search, Detail and original-source links browser-verified at 390×844 | PASS |
| Manual review | 20 multi-source Stories inspected for merges, terminology, titles, timelines, attribution and links | PASS |

This does not claim live AI quality, iOS/Android device validation, production infrastructure, licensing approval or product-market fit. The final real sample had no contradiction-labelled pair; contradiction is covered by a focused synthetic regression.

## Must pass

- Real fetch from multiple different F1 sources.
- Normalized Content with canonical URL and hash deduplication.
- Relevance, category, entity, claim and Chinese summary fields with validated structured output or explicit fallback status.
- Story creation, duplicate association, new development detection and timeline maintenance.
- Every Story has a non-empty evidence-bounded Chinese body; Standalone detail has no empty timeline; Developing detail exposes current body plus selective timeline significance.
- Today/Latest/Developing feed, Story Detail and basic Story/Driver/Team search.
- Original source links and attribution.
- Retry, logging, migrations and error handling.
- Obsidian knowledge base matches the implemented behavior.

## Final test

Run `Fetch → Normalize → AI → Story Match → Rank → API → App` on real data. Manually inspect at least 20 Stories for duplicate Stories, false merges, translation, F1 terms, titles, timeline, source attribution and ranking.

## Evidence rule

Local tests and previews prove local behavior only. Live source, provider, device, browser and production claims require their own observed evidence.

## Related

[[PROJECT]] · [[PRODUCT]] · [[V1_SCOPE]] · [[API]] · [[TESTING]] · [[OPERATIONS]] · [[DEVLOG]] · [[OPEN_ISSUES]]
