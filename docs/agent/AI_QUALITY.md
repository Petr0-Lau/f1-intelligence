# AI Quality

- `verified` The running service has AI disabled; the current production snapshot has 1,930 `heuristic` full-text bodies, 8 mixed-coverage bodies, and 251 RSS-only bodies.
- `unverified` Live-provider accuracy, readability, source fidelity, latency, token consumption, and cost. No paid-model experiment has been run in this overnight session.
- `verified` The product architecture requires structured, validated, versioned output and fail-closed editorial publishing.
- `verified` A deterministic heuristic display could overwrite a confirmed Story with an unconfirmed template; the confirmation-preservation regression and historical correction are now in place.
- `verified` The local heuristic writer repeated facts across outline sections. The outline now assigns each fact to one certainty-appropriate section, and the persistence boundary removes exact duplicate paragraphs. Historical exact duplicates: 3,710 → 0.

No prompt, provider, or retry policy will change until a bounded benchmark and a budget limit exist. A higher-cost live model is not an autonomous fallback.

Iteration 013 recovery used the deterministic heuristic path only; no paid-model call was introduced.

Iteration 014 changed only the deterministic relevance boundary; no AI provider, prompt, token, or cost behavior changed. Live headline quality remains `unverified` and AI stays disabled in production.
