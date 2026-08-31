# Frontend QA

## 2026-08-31 live Web check

- `verified` Desktop and 390px-wide Web views loaded real remote API data after the CORS fix; neither had console errors or a framework error overlay.
- `verified` A Story card opened its detail view and exposed timeline/source sections.
- `verified` The corrected official Lando Norris Story rendered as `OFFICIAL` with “已确认” on both viewports.
- `verified` Before the fix, the identical flow rendered `Failed to fetch`; the API was reachable but rejected the active localhost origin.
- `verified` A later desktop and 390px live check rendered the home feed and Story detail without console errors. The temporary browser back action reached `about:blank`; direct navigation restored the app, so this is not evidence of an app crash.
- `verified` Both viewports exposed repeated generic Chinese headlines despite different source titles. This is a headline-quality issue, not evidence to merge their Stories.
- `verified` Iteration 006 rechecked the real API on desktop and 390px: cards matching the two measured generic title templates expose their existing `title_en` as `原始标题`, no longer repeat the generic Chinese dek, and still open their Story detail.
- `verified` The only observed console warning was a Metro reconnect message left by restarting the local preview; no application error or framework overlay appeared.
- `unverified` loading, empty, missing-image, breaking-news, long-body, and device-native behavior still need dedicated cases.
- `open` Stored Chinese heuristic titles remain generic. The card-level source-title display is a safe reading aid, not a substitute for a bounded live-provider quality benchmark.

## 2026-08-31 residual non-F1 check

- `verified` Before experiment 010, the real 390px today feed exposed 2 standalone Indy cards in the first 30 API results, including generic Chinese Story titles.
- `verified` After the boundary/read-guard change, the same local 390px Web flow rendered the feed and screenshot with 0 Indy or MotoGP cards, no application console errors, and no framework overlay.
- `verified` The deployed remote today endpoint also returned 0 Indy and 0 MotoGP cards in the first 30 results after restart.
- `unverified` `Euro RX` is still not covered by the current marker list; one matching card remains visible and is intentionally monitored rather than broadened without another labelled sample.
