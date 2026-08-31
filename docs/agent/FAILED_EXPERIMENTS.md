# Failed Experiments

## 016 — Use deterministic draft text for MIXED-coverage bodies

- **Decision:** REJECTED
- **Problem:** `verified` the real remote database had 10 `MIXED`-coverage Stories; all 10 bodies started with the generic summary, including the Story opened in the live Web detail view.
- **Hypothesis:** reusing the existing heuristic draft whenever at least one linked source has `AVAILABLE` full text could expose more evidence in those bodies without a live-model call.
- **Experiment:** read-only replay selected only `AVAILABLE` rows for the heuristic editorial draft and appended the existing mixed-coverage caveat. No database rows were changed.
- **Result:** rejected. Every candidate became longer, but the output retained raw English/feed boilerplate and one sample pulled unrelated MotoGP text from a contaminated publisher excerpt. This is a readability and precision regression despite higher character count.
- **Follow-up:** keep the current conservative summary-plus-coverage fallback. Any stronger body synthesis needs a bounded labelled benchmark and, likely, a user-approved live AI budget or a safer fact extractor.

The obsolete Twikit List-timeline call is recorded in `EXPERIMENTS.md` as an upstream compatibility failure, not as a discarded project experiment. It remains deliberately avoided after its first HTTP 404 in a process lifetime.
