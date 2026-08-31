# Exact-title de-duplication benchmark — 2026-08-31

Status: `verified` production observation and replay. This is a narrow high-confidence slice for an exact-title guard, not a replacement for the required human-labelled multi-language clustering benchmark.

## Dataset

- Source: read-only production SQLite query over Story-linked Content.
- Selection: same normalized title, at least 24 characters, at least two source IDs, and at least two current Story IDs.
- Observed: 51 split groups containing 102 Content rows.
- Candidate guard: at least five `tokenize()` tokens, one shared non-FIA extracted entity, and no `roundup`, `round-up`, `Q&A`, or live-blog marker.
- Eligible groups: 43 of 51.

## Representative positive case

| Sources | Exact title | Historic state | New replay |
| --- | --- | --- | --- |
| RacingNews365 / GPToday | `Liam Lawson names 'most challenging' aspect of super-sub Red Bull appearance` | 2 Stories | `SAME_STORY`, 1.0 |

## Acceptance and limits

1. The exact Liam Lawson fixture must attach two Content rows to one standalone Story as `BACKGROUND`.
2. An identical broad roundup title must remain `RELATED_STORY` and not mutate a Story.
3. Historic database rows are not merged by this experiment.

The subsequent current-display replay saw 38 of the 51 old groups return `SAME_STORY`. That is a lower bound because some Story display titles changed after their first Content arrived. It must not be reported as an automatic historic cleanup. A future benchmark must contain 50 manually-labelled events / roughly 300 articles, multilingual paraphrases, wrong-merge negatives, timeline updates, and publication-time order.

## Local-snapshot replay — 2026-08-31

Tool: `python3 -m backend.dedupe_benchmark --db <sqlite>` (offline, read-only, never applies migrations).

Evidence: `verified` replay over the local snapshot `backend/data/f1.db` (2026-08-28 copy); `inferred` production generalization, because the snapshot predates the 51-group production query and may omit later content.

Measured: 23 split groups / 46 Content rows (same normalized title, ≥24 characters, ≥2 sources, ≥2 stories). All 23 historically split pairs replayed:

- Guard-eligible pairs: **15 of 23**. Every eligible pair classifies `SAME_STORY` — the conservative guard is fully consistent with the classifier on this slice.
- Guard-ineligible pairs: **8** — `no_shared_entity` ×5, `short_title` ×2, `title_mismatch` ×1. Seven stay non-mutating (`UNRELATED` ×4, `RELATED_STORY` ×2), matching design intent.
- Documented discrepancy: the only `SAME_STORY` outside the guard is `fia confirms no fresh aduo upgrades after second review`, an exact FIA-only title. The guard documented here requires a shared **non-FIA** entity, while `classify()`'s strong-signal branch counts FIA inside `entity_overlap` and still merges. Current behavior is measured, not automatically changed: historic rows stay untouched, and a human-labelled decision should precede any guard/code alignment.
- `title_mismatch` case (`raikkonens son eyeing f1 academy programs`) is a punctuation variant (`’` vs `'`) that groups under lenient normalization but fails `_same_specific_title()`'s raw `strip().casefold()` comparison — a candidate tightening point for the future labelled benchmark.

Next step remains the human-labelled 50-event / ~300-article multilingual benchmark before tuning fuzzy matching.
