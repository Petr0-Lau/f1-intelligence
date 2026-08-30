# Auto-discovered Issues

Priority is `impact × frequency × confidence / estimated change cost`, each input 1–5. Scores prioritize investigation; they do not authorize unsafe changes.

| ID | State | Priority | Evidence and next safe action |
| --- | --- | ---: | --- |
| ISSUE-001 | mitigated, monitor | 125 | `verified` X's legacy List timeline is HTTP 404. The deployed member-rotation path restored primary ingestion. Recheck only if primary health degrades. |
| ISSUE-002 | open | 33.3 | `verified` List member metadata works and a direct account query can be rate-limited; `unverified` full-list freshness. Observe at least one full rotation before altering cadence, cache, or source priority. |
| ISSUE-003 | observe | 20 | `verified` ESPN still returns HTTP 403; NewsOnF1 has recovered. Measure ESPN output and a lawful replacement before disabling or changing retry policy. |
| ISSUE-004 | resolved | 80 | `verified` Expo Web on a non-8081 local port failed CORS despite an available API. Loopback-only CORS now passes browser and regression checks. |
| ISSUE-005 | open | 12 | `verified` the live home feed shows separate Story cards with the same generic Chinese Lando Norris contract title. `inferred` some represent the same event. Build a labeled real-sample benchmark before adjusting the conservative matcher. |
| ISSUE-006 | resolved, monitor | 125 | `verified` 1,926 heuristic FULLTEXT bodies contained 3,710 exact repeated paragraphs. The shared write boundary and local outline were corrected; backup-backed cleanup reduced the exact-duplicate count to 0. Recheck after the next heuristic body generation cycle. |
