# AI Quality

- `verified` The running service has AI disabled; the current production snapshot has 1,930 `heuristic` full-text bodies, 8 mixed-coverage bodies, and 251 RSS-only bodies.
- `unverified` Live-provider accuracy, readability, source fidelity, latency, token consumption, and cost. No paid-model experiment has been run in this overnight session.
- `verified` The product architecture requires structured, validated, versioned output and fail-closed editorial publishing.
- `verified` A deterministic heuristic display could overwrite a confirmed Story with an unconfirmed template; the confirmation-preservation regression and historical correction are now in place.
- `verified` The local heuristic writer repeated facts across outline sections. The outline now assigns each fact to one certainty-appropriate section, and the persistence boundary removes exact duplicate paragraphs. Historical exact duplicates: 3,710 → 0.

No prompt, provider, or retry policy will change until a bounded benchmark and a budget limit exist. A higher-cost live model is not an autonomous fallback.

Iteration 013 recovery used the deterministic heuristic path only; no paid-model call was introduced.

Iteration 014 changed only the deterministic relevance boundary; no AI provider, prompt, token, or cost behavior changed. Live headline quality remains `unverified` and AI stays disabled in production.

Iteration 015 changed only deterministic title alias/predicate coverage. A fixed replay of 50 remote source headlines reduced generic fallback titles from 38 to 32; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled and no provider tokens or cost were used.

Iteration 016 tested a read-only deterministic body replay for `MIXED` coverage. All 10 candidates were longer, but raw feed boilerplate and one unrelated MotoGP excerpt made the output less trustworthy; the experiment was rejected and no body was rewritten.

Iteration 017 changed only NewsOnF1 scheduling. AI remains disabled; no prompt, provider, token, retry, quality, or cost behavior changed.

Iteration 018 changed only the deterministic heuristic for observed Japanese headline entities and signals. The fixed replay improved generic fallback from 32/50 to 28/50 without a provider call; independent live-provider accuracy and readability remain `unverified`.

Iteration 019 changed only Twikit freshness observability and health reporting. AI remains disabled; no prompt, provider, token, retry, quality, or cost behavior changed.

Iteration 020 changed only the `f1-analysis` RSS polling interval after repeated HTTP/rate-limit failures. AI remains disabled; no prompt, provider, token, retry, quality, or cost behavior changed.

The follow-up heuristic entity guard (`ff012de`) fixed one observed Spanish-title false positive (`spa` inside `España`) through ASCII word boundaries. It used no provider call and does not establish multilingual entity recall.

Iteration 021 changed only read-time ranking weights for the existing deterministic category/status fields. AI remains disabled; no prompt, provider, token, retry, quality, or cost behavior changed. The weights are an interim unlabelled signal, not an AI quality score.

Iteration 022 changed only the deterministic non-F1 relevance boundary to ignore observed broadcaster branding when checking title anchors. AI remains disabled; no prompt, provider, token, retry, quality, or cost behavior changed. The one-card sample improvement is a visibility/intake measure, not a semantic headline-quality score.

Iteration 023 changed only deterministic read-time ranking for a narrow set of observed social-promotion markers. AI remains disabled; no prompt, provider, token, retry, quality, or cost behavior changed. The promotion-count reduction is a ranking/visibility measure, not an AI quality score.

Iteration 024 added a deterministic write/display guard for source-language heuristic `FULLTEXT` bodies. AI remains disabled; no provider tokens, prompt calls, retries, or cost were used. The guard deliberately chooses a conservative Chinese summary plus coverage note instead of presenting unverified source-language text as a translated body. Live-provider output is unchanged; richer synthesis remains pending the existing bounded-budget approval.

Iteration 025 added four deterministic branches for observed English headline phrase families and a bounded display-only replay for historic generic titles. The fixed sample and production replay improved template rates, but this is not an accuracy or readability judge. AI remains disabled; no provider tokens, prompt calls, retries, or cost were used. Multilingual semantic quality and live-provider quality remain unverified.

Iteration 026 changed only deterministic Story matching for one observed article/social pair. AI remains disabled; no provider tokens, prompts, retries, quality scores, or cost were used. The pair replay improvement is a clustering signal, not an AI-quality measurement.

Iteration 027 changed only deterministic headline classification. It removed four observed lexical false positives in a fixed real-title replay; AI remains disabled, with no provider tokens, prompts, retries, quality scores, or cost. This is an accuracy guard, not evidence of live-provider quality or multilingual semantic coverage.

Iteration 028 changed only deterministic headline coverage for one observed English phrase family. A fixed remote Today sample reduced generic display titles 16 → 14; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled and no provider tokens, prompts, retries, quality scores, or cost were used. Broader multilingual and live-provider quality remain `unverified`.

Iteration 029 changed only deterministic coverage for two observed Norris contract phrase families. The fixed remote Today sample reduced generic display titles 14 → 12; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled and no provider tokens, prompts, retries, quality scores, or cost were used. Broader multilingual and live-provider quality remain `unverified`.

Iteration 030 changed only deterministic Story matching for one observed Lawson/Red Bull cross-source pair. No prompt, provider, token, retry, quality-score, or cost behavior changed; the six real-title replays moved from `RELATED_STORY` to `SAME_STORY` at 0.99–1.0. This is a narrow clustering signal, not evidence of live-provider editorial quality. AI remains disabled.

Iteration 031 changed only deterministic headline coverage for the observed Antonelli 2025-difficulty/2026-championship phrase family. English, Portuguese, and Italian regression cases pass, and two live cards now have a concrete Chinese display title. AI remains disabled; no provider tokens, prompts, retries, quality judge, or cost were used. The 65 → 63 generic-title change is a template-rate metric, not an independent accuracy or readability score.

Iteration 032 changed only deterministic headline coverage for the observed Pirelli/Alonso safety-talks failure phrase family. The fixed 100-card replay reduced generic display titles 64 → 62; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled; no provider tokens, prompts, retries, quality judge, or cost were used. Broader multilingual and live-provider quality remain `unverified`.

Iteration 033 changed only deterministic headline coverage for the observed Audi momentum-warning phrase family. The fixed 100-card replay reduced generic display titles 62 → 60; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled; no provider tokens, prompts, retries, quality judge, or cost were used. Broader multilingual and live-provider quality remain `unverified`.

Iteration 034 changed only deterministic headline coverage for the observed Ralf Schumacher jet-ski accident phrase family. The fixed replay reduced generic display titles 61 → 60; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled; no provider tokens, prompts, retries, quality judge, or cost were used. Broader multilingual and live-provider quality remain `unverified`.

Iteration 035 changed only deterministic headline coverage for the observed Italian Grand Prix schedule phrase family. The fixed replay reduced generic display titles 59 → 58; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled; no provider tokens, prompts, retries, quality judge, or cost were used. Broader multilingual and live-provider quality remain `unverified`.

Iteration 036 changed only deterministic headline coverage for the observed Red Bull/Mekies/Verstappen good-chemistry phrase family. The fixed replay reduced generic display titles 59 → 58; this is a template-rate measure, not an independent accuracy or readability score. AI remains disabled; no provider tokens, prompts, retries, quality judge, or cost were used. Broader multilingual and live-provider quality remain `unverified`.
