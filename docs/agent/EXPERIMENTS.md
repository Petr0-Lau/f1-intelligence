# Experiments

## 001 — Twikit private List compatibility

- **Decision:** ACCEPTED
- **Problem:** Twikit 2.3.3's `ListLatestTweetsTimeline` request returned HTTP 404 even though authenticated List metadata and members were readable.
- **Evidence:** the owner-facing X List page issued a failed timeline request; the server reproduced the GraphQL 404. `ListMembers` succeeded. A direct account timeline request was rate-limited after repeated GraphQL calls.
- **Hypothesis:** use the working authenticated List-members endpoint as selection evidence, then rotate a single member timeline between polls; this preserves the primary Twikit path without immediately falling back to Agent-Reach.
- **Change:** cache List members for 30 minutes; after the failed legacy endpoint, rotate one member's `UserTweets` request. Do not bypass rate limits.
- **Validation:** `verified` 39 local tests passed; `verified` 40 deployed-server tests passed; `verified` deployed primary path received 38 tweets, 1 new, with no fallback.
- **Ceiling / side effect:** `unverified` end-to-end freshness across the full List. One account per 120-second poll trades coverage for rate-limit safety; retain only while monitored.
- **Commit:** `83f5e0d fix(x-reader): recover List ingestion after obsolete timeline endpoint`
