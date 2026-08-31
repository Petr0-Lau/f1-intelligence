# Story Engine

## Story semantics

`Story` is the user-facing article, not automatically a continuing event. Every new Story starts as `STANDALONE` with `timeline_enabled=0`. A later Content can upgrade it to `DEVELOPING` only when the matcher finds the same real-world event plus a meaningful change.

## Matching stages

1. Reject exact URL/content duplicates.
2. Extract claims and normalized entities.
3. Retrieve at most 100 candidates from the last 14 days.
4. Score title-only entities, normalized title terms, event/topic labels and recency-independent overlap.
5. Apply conservative classification: `SAME_STORY`, `NEW_DEVELOPMENT`, `RELATED_STORY`, `CONTRADICTING_CLAIM`, or `UNRELATED`.
6. Map a confirmed event relation to `FIRST_REPORT`, `UPDATE`, `CONFIRMATION`, `DENIAL`, `CONTRADICTION` or `OFFICIAL_CONFIRMATION`; `BACKGROUND` and `COMMENTARY` never enable a timeline.
7. Only merge or update when the relationship is sufficiently clear; otherwise create a new Standalone Story.

## Rules

- Same driver/team keyword is not enough.
- Certainty changes are claims/timeline events, not automatic Story merges.
- A later official confirmation updates status, title, summary, body and timeline; it does not erase the earlier report.
- Contradiction is preserved as a separate claim and source relationship.
- False Merge has higher cost than duplicate Story.
- Missing event labels do not block a match; two explicit different event labels do.
- Roundups, Q&A and live-blog titles are `RELATED_STORY` and never mutate a narrow Story.
- Negation is limited to explicit claim markers; viewpoint phrases such as `didn't understand` are not treated as contradictions.

## Timeline

Timeline is enabled only after a meaningful event relationship is observed. Its events describe event changes, not article publication volume: first report, update, confirmation, denial, contradiction or official confirmation. Repeated reports with no new fact attach as sources without adding an event. Each event has significance and supporting Content IDs; only `NORMAL`, `MAJOR` and `DECISIVE` events are exposed.

## V1 ceiling

The first implementation uses bounded candidate scans and token/entity overlap. `ponytail:` ceiling: O(n) candidate scan per new item within the local Story window; move to PostgreSQL full-text/vector retrieval only after fixtures or real volume show it is the bottleneck.

## Related

[[PRODUCT]] · [[ARCHITECTURE]] · [[DATA_MODEL]] · [[AI_PIPELINE]] · [[RANKING]] · [[TESTING]] · [[CODE_MAP]] · [[OPEN_ISSUES]]
