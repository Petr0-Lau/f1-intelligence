# Failed Experiments

## 016 — Use deterministic draft text for MIXED-coverage bodies

- **Decision:** REJECTED
- **Problem:** `verified` the real remote database had 10 `MIXED`-coverage Stories; all 10 bodies started with the generic summary, including the Story opened in the live Web detail view.
- **Hypothesis:** reusing the existing heuristic draft whenever at least one linked source has `AVAILABLE` full text could expose more evidence in those bodies without a live-model call.
- **Experiment:** read-only replay selected only `AVAILABLE` rows for the heuristic editorial draft and appended the existing mixed-coverage caveat. No database rows were changed.
- **Result:** rejected. Every candidate became longer, but the output retained raw English/feed boilerplate and one sample pulled unrelated MotoGP text from a contaminated publisher excerpt. This is a readability and precision regression despite higher character count.
- **Follow-up:** keep the current conservative summary-plus-coverage fallback. Any stronger body synthesis needs a bounded labelled benchmark and, likely, a user-approved live AI budget or a safer fact extractor.

The obsolete Twikit List-timeline call is recorded in `EXPERIMENTS.md` as an upstream compatibility failure, not as a discarded project experiment. It remains deliberately avoided after its first HTTP 404 in a process lifetime.

## 025a — Reparse every historic generic title on each API request

- **Decision:** REJECTED and replaced by a bounded phrase gate.
- **Problem:** `verified` historic generic titles remained visible after the deterministic heuristic gained new phrase coverage.
- **Experiment:** the API re-ran entity extraction and the current heuristic for every generic historic title during list/detail serialization, without changing stored rows.
- **Result:** remote Today and Latest latency rose from roughly 450 ms to about 1.4 s median. This was a clear performance regression, so the broad path was not retained.
- **Follow-up:** `c3cb995` gates display reparsing to the four measured phrase families; final stabilized medians returned to 463.22 ms (Today) and 460.48 ms (Latest). No production data was rewritten.

Iteration 028 added no rejected experiment; the phrase gate was accepted after the fixed-sample replay and remote regression checks.

Iteration 029 added no rejected experiment; the two Norris phrase gates passed the fixed replay, remote regression checks, and DOM smoke without a measurable latency regression.

Iteration 030 added no rejected product experiment. An intermediate implementation omitted the internal title-entity import; the local focused tests caught the `NameError` immediately, it was corrected before final remote verification, and no data mutation was retained.

Iteration 031 added no rejected experiment. The first local test replay exposed that the Italian variant says `momenti difficili` rather than spelling out `2025`; the predicate was tightened to require the observed Italian phrase or the explicit 2025 marker before the committed deployment. No failed code was retained.

Iteration 032 added no rejected product experiment. An initial test insertion used the prior function's `common` fixture and failed with `NameError`; the assertions were moved to the owning test before commit. No production code or data from the failed test state was retained.

Iteration 033 added no rejected product experiment. The exact Audi branch passed focused/full tests, remote regression, and the fixed replay; no failed production code or data mutation was retained.

Iteration 034 added no rejected product experiment. The Ralf Schumacher jet-ski accident predicate passed the fixed replay, remote tests, API checks, and DOM smoke; no historical title backfill or data merge was attempted.

Iteration 035 added no rejected product experiment. The Italian Grand Prix schedule predicate passed the fixed replay, remote tests, API checks, and DOM smoke; no historical title backfill or data merge was attempted.

Iteration 036 added no rejected product experiment. The Red Bull chemistry predicate passed the fixed replay, remote tests, API checks, and DOM smoke; no historical title backfill or data merge was attempted.
