# Product

## Positioning

F1 Intelligence turns a noisy stream of Formula 1 reporting into readable Chinese Stories. A Story is a user-facing news article assembled from one or more source reports; only a clearly evolving real-world event receives a timeline.

## Target user

Primary hypothesis: a Chinese-speaking F1 follower who follows official announcements, English specialist media, journalists and selected Chinese discussion, but cannot efficiently reconcile duplicate or contradictory reports. This is a product hypothesis, not externally validated research.

## Core concepts

- `Source Content`: Article, RSS item, press release, post or video transcript.
- `Claim`: a structured statement extracted from Source Content, retaining certainty and confirmation state.
- `Story`: the user-facing article that can accumulate sources and claims. It is `STANDALONE` by default and becomes `DEVELOPING` only when a later report represents a meaningful event change.

## Product invariants

1. Story is the default reading object; raw articles are supporting evidence.
2. Uncertainty is preserved. `may`, `reportedly`, and `confirmed` cannot collapse into one certainty level.
3. A false merge is more harmful than a duplicate Story.
4. Every summary and body paragraph is generated from source-bound facts; timeline events link back to meaningful source changes.
5. English original sources are preferred when a Chinese article is a repost or translation.
6. The client presents an original Story body and source excerpts/links, never a republished full third-party article.

## Core flow

`Today → Story Card → Story Detail → summary / body / status / optional timeline / sources → original source`

## Success signal

For the V1 test set, a reviewer can inspect at least 20 generated Stories and identify the event, confirmation state, source diversity, timeline and original links without opening duplicate reports. Product-market fit, retention and willingness to pay remain unverified.

## Explicit non-goals

Comments, community, DM, fantasy, live timing, telemetry, AI chat, poster generation, social network, full race hub, ML recommendations, subscription, ads, paywall, complex CMS, multi-editor admin, and a video player system.

## Related

[[PROJECT]] · [[V1_SCOPE]] · [[USER_EXPERIENCE]] · [[STORY_ENGINE]] · [[SOURCE_STRATEGY]] · [[V1_ACCEPTANCE]]
