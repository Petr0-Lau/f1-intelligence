# Frontend QA

## 2026-08-31 live Web check

- `verified` Desktop and 390px-wide Web views loaded real remote API data after the CORS fix; neither had console errors or a framework error overlay.
- `verified` A Story card opened its detail view and exposed timeline/source sections.
- `verified` The corrected official Lando Norris Story rendered as `OFFICIAL` with “已确认” on both viewports.
- `verified` Before the fix, the identical flow rendered `Failed to fetch`; the API was reachable but rejected the active localhost origin.
- `unverified` loading, empty, missing-image, breaking-news, long-body, and device-native behavior still need dedicated cases.
- `open` Repeated generic Chinese titles are visible in the live feed. This is a content/aggregation observation, not evidence to merge cards automatically.
