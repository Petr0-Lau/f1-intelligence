# Auto-discovered Issues

Priority is `impact × frequency × confidence / estimated change cost`, each input 1–5. Scores prioritize investigation; they do not authorize unsafe changes.

| ID | State | Priority | Evidence and next safe action |
| --- | --- | ---: | --- |
| ISSUE-001 | mitigated, monitor | 125 | `verified` X's legacy List timeline is HTTP 404. The deployed member-rotation path restored primary ingestion. Recheck only if primary health degrades. |
| ISSUE-002 | open | 33.3 | `verified` List member metadata works and a direct account query can be rate-limited; `unverified` full-list freshness. Observe at least one full rotation before altering cadence, cache, or source priority. |
| ISSUE-003 | observe | 7.5 | `verified` one RSS source returned HTTP 403 and one timed out in the baseline sample. Do not change parsers or disable sources unless this repeats with source-level evidence. |
