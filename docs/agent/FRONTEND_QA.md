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
- `verified` At the end of experiment 010, `Euro RX` was still an observed unclassified gap; experiment 011 addresses it with three title variants.

## 2026-08-31 Euro RX check

- `verified` Before experiment 011, the real remote today feed contained 1 Euro RX card in the first 30 results.
- `verified` After adding bounded Euro RX markers, the local and remote today feeds contained 0 Euro RX cards in the first 30 results; the 390px screenshot and DOM had no Euro RX, Indy, or MotoGP cards and no application console errors.
- `unverified` Other racing-series names not covered by the marker list still require sampled evidence before any further expansion.

## 2026-08-31 ingestion-recovery baseline

- `verified` Before starting the local backend, the real Expo Web page showed its explicit connection-error state (`Failed to fetch`); this was an environment baseline, not a product regression.
- `verified` After starting the existing local API, the real Today page rendered current data with 13 accessible buttons; the first Story card opened a detail view containing `正文` and `SOURCES`, with no `Failed to fetch` text.
- `verified` `npm run typecheck` passed. No frontend code changed in this iteration; the recovery experiment is backend-only.

## 2026-08-31 strong non-F1 context check

- `verified` The local Expo Web page still rendered the real Today data state with 13 accessible buttons, no `Failed to fetch` text, and no browser error logs after the backend relevance change.
- `verified` The first Story detail still exposed `正文`, source links, and the optional timeline; the captured desktop viewport retained the intended compact editorial hierarchy.
- `verified` The deployed remote Latest 50 contained 0 `Milwaukee Mile`, `RAV4`, `Civic`, or `Super Duty` marker cards after the change (3 before deployment).
- `verified` `npm run typecheck` passed; no frontend files changed.
- `unverified` The sample still contains 38 generic heuristic Chinese titles in Latest 50 (76%); this remains blocked on user-approved live AI budget and benchmark.

## 2026-08-31 iteration 015 check

- `verified` `npm run typecheck` passed after the headline experiment; no frontend files changed.
- `verified` The backend-only deploy left the existing desktop/390px real-data feed and Story-detail smoke baseline unchanged; no new browser error was observed.
- `verified` The stored Latest 50 still contains 38 generic titles because this experiment does not rewrite historical Stories; the deployed deterministic replay produces 32/50 generic outputs for future enrichment.
- `unverified` Visual improvement from the new aliases cannot be demonstrated until newly ingested Stories render those titles; a reprocessing pass would be a separate data-mutation experiment.

## 2026-08-31 iteration 016 body baseline

- `verified` Local Expo Web against the real local API rendered the feed and opened the Ralf Schumacher Story detail without an application error or framework overlay.
- `verified` The detail body for that `MIXED`-coverage Story is the generic summary plus the coverage note, while the source preview exposes a longer available source excerpt.
- `verified` A read-only candidate to surface that excerpt through the deterministic body writer was rejected because one candidate included unrelated MotoGP feed text; no frontend or stored Story data changed.

## 2026-08-31 iteration 017 source-backoff check

- `verified` No frontend code changed. The existing real-data Today/Story-detail smoke and `npm run typecheck` baseline remain applicable.
- `verified` NewsOnF1 scheduling changed only backend polling cadence; no UI route, payload, or rendering contract changed.

## 2026-08-31 iteration 018 check

- `verified` Local Expo Web rendered the real Today feed; the captured viewport showed the compact masthead/card hierarchy and the generic-title/source-headline fallback with no visible app error.
- `verified` Clicking the first real Story opened Detail with `正文`, coverage status, source previews, and original-source links. No application error or framework overlay appeared.
- `verified` `npm run typecheck` passed. No frontend code changed; the stored API sample still shows 38/50 generic titles because this experiment only changes future enrichment.

## 2026-08-31 iteration 019 check

- `verified` Local Expo Web loaded the real local API at `127.0.0.1:18081`; the desktop screenshot retained the compact Story-first card hierarchy and the `原始标题` source-title fallback.
- `verified` The first Story card opened its detail view with `正文`, coverage status, source previews, and original-source links; no application error or framework overlay appeared.
- `verified` `npm run typecheck` passed. No frontend files or UI-used API contracts changed; this iteration only adds fields inside `/api/health`.

## 2026-08-31 iteration 020 check

- `verified` Local Expo Web loaded real API data on Today and opened the first Story detail; the compact Story-first layout and `原始标题` fallback remained visible.
- `verified` Story detail exposed `正文`, coverage status, source previews, and original-source links. Browser console error logs were empty; the optional missing editorial draft request remains an expected 404 handled by the client.
- `verified` `npm run typecheck` passed. No frontend or API payload consumed by the UI changed; this iteration only changed RSS scheduling.

## 2026-08-31 iteration 021 check

- `verified` Local Expo Web rendered the real Today feed after the ranking change; the TOP STORIES cards moved from newest generic updates to higher-signal Norris contract, team-order, radio, technical, and penalty items.
- `verified` The first Story opened its detail view with `正文`, coverage status, source preview, and original-source link; browser error logs were empty. The optional editorial-draft request remained an expected handled 404.
- `verified` `npm run typecheck` passed. No frontend code or payload contract changed; only server-side Today ordering changed.
- `verified` Iteration 022 changed only backend relevance filtering; `npm run typecheck` passed and no frontend files or UI payload contracts changed. The prior real-data desktop/390px Story-detail smoke remains the applicable visual baseline; no new screenshot or browser-performance claim is made for this backend-only round.

## 2026-08-31 iteration 023 check

- `verified` Local Expo Web rendered the deployed real-data Today feed; the first cards were substantive F1 stories rather than the previously observed magazine promotion. Latest remains freshness ordered and may still display a promotion card.
- `verified` Clicking the first Today card opened Story detail with `正文`, coverage status, source preview, and original-source link; no visible application error or framework overlay appeared. The optional editorial-draft request remained an expected handled 404.
- `verified` `npm run typecheck` passed. No frontend code, route, or API payload contract changed; this round changed only server-side Today ordering.

## 2026-08-31 iteration 024 check

- `verified` Local Expo Web rendered the deployed real-data Today feed and opened the first Story detail. The `正文` now showed the conservative Chinese summary/coverage note instead of the prior raw source-language claim text; source previews and original-source links remained visible.
- `verified` No visible application error or framework overlay appeared during the DOM smoke. `npm run typecheck` passed; no frontend files or UI route contracts changed.
- `unverified` This was a DOM smoke check, not a new screenshot, browser performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 025 check

- `verified` Local Expo Web rendered the deployed real-data Today feed. The first cards displayed the new specific Chinese titles and aligned leads for the observed phrase families; unmatched historic rows kept their existing title/source fallback.
- `verified` Clicking the first card opened Story detail with the same title in `导语`, conservative `正文`, coverage status, source previews, and original-source links. No visible application error or framework overlay appeared.
- `verified` `npm run typecheck` passed. No frontend files, route, or payload contract changed; this was a backend display-only experiment.
- `unverified` This was a DOM smoke check, not a new screenshot, browser-performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 026 check

- `verified` Local Expo Web rendered the deployed real-data feed and showed the two historic Norris/McLaren cards with the same specific displayed title; this confirms the duplicate remains visible because historic rows were not merged.
- `verified` The first Story detail opened with title, `导语`, conservative `正文`, coverage status, source previews, and original-source links; no visible application error or framework overlay appeared.
- `verified` `npm run typecheck` passed. No frontend files, routes, or payload contracts changed; the experiment is an ingestion/matching boundary.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 028 check

- `verified` Local Expo Web rendered the remote-data Today feed and displayed the new specific `马克斯·维斯塔潘新合同或令车手市场趋于平静` title for both observed silly-season cards; the remaining unmatched generic cards retained their source-title fallback.
- `verified` Clicking the specific card opened Story detail with the same title in `导语`, conservative `正文`, coverage status, source preview, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or payload contracts changed; this was a backend deterministic display/intake experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 029 check

- `verified` Local Expo Web rendered the remote-data Today feed and displayed `兰多·诺里斯新合同折射F1车手市场趋于沉寂`; the second observed Norris contract title was confirmed in the post-deploy API payload.
- `verified` Clicking the specific card opened Story detail with the title, `导语`, conservative `正文`, coverage status, source previews, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic display/intake experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 030 check

- `verified` Local Expo Web rendered the remote-data Today feed after the Story-matching deployment. Clicking the first real card opened a Story detail with `Story`, `导语`, `正文`, `SOURCES`, and two source links.
- `verified` Browser error/warn logs were empty and `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend matching experiment.
- `unverified` The DOM smoke did not prove that the three historic Lawson cards were visually merged; the experiment intentionally leaves historic rows separate and only changes future attachment behavior. This was not a screenshot, browser-performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 031 check

- `verified` Local Expo Web rendered the deployed real-data Today feed and exposed the normal card hierarchy with titles, leads, entities, source counts, and update times.
- `verified` Clicking the first card opened Story detail with `Story`, `导语`, `正文`, `SOURCES`, source preview, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic headline experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit; rolling card order means the two Antonelli cards were not required to be the first card.

## 2026-08-31 iteration 032 check

- `verified` Local Expo Web rendered the remote-data Today feed with the normal card hierarchy, titles, leads, entities, source counts, and relative update times.
- `verified` Clicking the first real card opened Story detail with `Story`, `导语`, `正文`, `SOURCES`, source preview, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic headline experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit; the rolling feed did not place the Pirelli cards first.

## 2026-08-31 iteration 033 check

- `verified` Local Expo Web rendered the remote-data Today feed with the normal card hierarchy, titles, leads, entities, source counts, and relative update times after the Audi deployment.
- `verified` Clicking the first real card opened Story detail with `Story`, `导语`, `正文`, `SOURCES`, source preview, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic headline experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit; the rolling feed did not place the Audi cards first.

## 2026-08-31 iteration 034 check

- `verified` Local Expo Web rendered the remote-data Today feed with the normal card hierarchy, titles, leads, entities, source counts, and relative update times after the Ralf headline deployment.
- `verified` Clicking the first real card opened Story detail with `Story`, `导语`, `正文`, source preview, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic headline experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit; the rolling feed did not place the Ralf card first.

## 2026-08-31 iteration 035 check

- `verified` Local Expo Web rendered the remote-data Today feed with the normal card hierarchy, titles, leads, entities, source counts, and relative update times after the Italian GP schedule deployment.
- `verified` Clicking the first real card opened Story detail with `Story`, `导语`, `正文`, source preview, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic headline experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit; the rolling feed did not place the schedule card first.

## 2026-08-31 iteration 027 check

- `verified` Local Expo Web rendered the deployed real-data Today feed; cards showed titles, leads, entities, source counts, and relative update times without a visible error overlay.
- `verified` Clicking the first card opened Story detail with title, `导语`, conservative `正文`, coverage status, source preview, and original-source links.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; the experiment is deterministic headline enrichment only.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit.

## 2026-08-31 iteration 036 check

- `verified` Local Expo Web rendered the remote-data Today feed with the normal card hierarchy and displayed `梅基斯与维斯塔潘默契良好，红牛持续重建` for the observed two-source card.
- `verified` Clicking that card opened Story detail with the same title, `导语`, conservative `正文`, source previews, and original-source links. Browser error/warn logs were empty.
- `verified` `npm run typecheck` passed. No frontend files, routes, or API payload contracts changed; this was a backend deterministic headline experiment.
- `unverified` This was a DOM smoke check, not a screenshot, browser-performance profile, or mobile-device visual audit.
