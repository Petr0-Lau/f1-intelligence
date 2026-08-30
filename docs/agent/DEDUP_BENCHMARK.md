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
