# User Experience

## Navigation

Bottom navigation has three destinations: `Today`, `Latest`, `Search`. Story Detail is pushed from a Story Card; Source Browser is a simple source list/filter surface.

## Today

1. `Top Stories`: important current Stories, not merely newest items.
2. `Developing`: Stories with recent source velocity or new developments.
3. `Latest`: recent updates for users who want the full stream.

## Story Card

Title, summary/dek, status, category, entity chips, source count and updated time. Cards do not show the full body. Status wording explains uncertainty without showing fake precision scores.

## Story Detail

### Standalone Story

Title, status, summary, body, source coverage and source list. No empty timeline block is rendered.

### Developing Story

Title, status, summary, body, meaningful event timeline and source list. The body is the current complete synthesis; the timeline is its historical change log. Each source opens its original URL.

## States

Every feed supports loading, empty, error and retry states. The app must never replace a failed live fetch with invented news.

## Visual direction

Dense but calm sports-media typography. Speed comes from hierarchy, timestamps and status accents, not HUDs, carbon textures, neon, excessive gradients, giant logos or glassmorphism.

## Related

[[PRODUCT]] · [[V1_SCOPE]] · [[RANKING]] · [[API]] · [`mobile/App.tsx`](../mobile/App.tsx) · [[V1_ACCEPTANCE]]
