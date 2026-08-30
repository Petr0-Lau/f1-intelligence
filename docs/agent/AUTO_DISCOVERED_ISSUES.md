# Auto-discovered Issues

Priority is `impact × frequency × confidence / estimated change cost`, each input 1–5. Scores prioritize investigation; they do not authorize unsafe changes.

| ID | State | Priority | Evidence and next safe action |
| --- | --- | ---: | --- |
| ISSUE-001 | mitigated, monitor | 125 | `verified` X's legacy List timeline is HTTP 404. The deployed member-rotation path restored primary ingestion. Recheck only if primary health degrades. |
| ISSUE-002 | open | 33.3 | `verified` List member metadata works and a direct account query can be rate-limited; `unverified` full-list freshness. Observe at least one full rotation before altering cadence, cache, or source priority. |
| ISSUE-003 | observe | 20 | `verified` ESPN alternates between WAF HTTP 403/202 and an empty parsed feed; it is not currently ingestible. Measure a lawful replacement and coverage before disabling or changing retry policy. |
| ISSUE-004 | resolved | 80 | `verified` Expo Web on a non-8081 local port failed CORS despite an available API. Loopback-only CORS now passes browser and regression checks. |
| ISSUE-005 | mitigated, monitor | 100 | `verified` 1,820 of 2,190 Chinese Story titles (83.1%) use a generic “相关报道出现新进展 / 合同谈判出现新进展” template. The real-source presentation benchmark found 45 of the newest 50 were generic; cards now show the already-returned source headline instead of repeating the template as a dek. Stored Chinese title quality remains an open AI-quality problem. |
| ISSUE-006 | resolved, monitor | 125 | `verified` 1,926 heuristic FULLTEXT bodies contained 3,710 exact repeated paragraphs. The shared write boundary and local outline were corrected; backup-backed cleanup reduced the exact-duplicate count to 0. Recheck after the next heuristic body generation cycle. |
| ISSUE-007 | mitigated, monitor | 125 | `verified` production replay found 29 pure non-F1 series items accepted by the old relevance rule. The new title-boundary filter rejects them while retaining an observed F1 crossover case; historic evidence remains untouched. |
| ISSUE-008 | open, approval required | 40 | `verified` production AI rewriting is disabled, so multilingual source titles fall back to deterministic templates. The UI mitigation preserves source evidence, but a real Chinese-title-quality benchmark requires a bounded provider budget and explicit cost limit. |
| ISSUE-009 | mitigated, monitor | 100 | `verified` 51 exact-title cross-source groups (102 Content rows) were historically split across Stories; 43 meet the new specific-title guard. Future exact-title evidence now attaches conservatively. Historic data remains unchanged; build a broader labelled clustering benchmark before tuning fuzzy matching. |
