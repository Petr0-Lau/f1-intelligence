# Performance

## Baseline — 2026-08-31

- `verified` API health endpoint: 3.867 ms from one localhost request.
- `verified` Today-story endpoint (`limit=20`): 105.092 ms from one localhost request.
- `verified` Backend service memory at observation: 79.6 MiB.
- `unverified` P50/P95 API latency, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

No performance change is justified by one sample. Collect a repeatable distribution before profiling or optimizing.

## Baseline — iteration 013

- `verified` Remote `/api/health` samples: 4.6–74.1 ms (three samples; the first sample includes process/cache variance).
- `verified` Remote `/api/stories?section=latest&limit=20` samples: 407–564 ms (three samples).
- `verified` Remote uvicorn RSS at observation: approximately 105.6 MiB.
- `verified` Recovery adds no network fetch or live-model call; no latency regression was accepted from this backend-only change.
- `unverified` P50/P95 distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

## Observation — iteration 016

- `verified` The rejected mixed-body replay performed no additional network or provider work and introduced no runtime change; the iteration 015 latency baseline remains the applicable performance comparison.

## Baseline — iteration 014

- `verified` Remote `/api/health` samples: 4.25–4.61 ms (three localhost samples).
- `verified` Remote `/api/stories?section=latest&limit=20` samples: 423–435 ms (three localhost samples).
- `verified` Remote uvicorn RSS after controlled restart: 109,568 KiB (approximately 107.0 MiB).
- `verified` The relevance guard performs an in-memory read filter and did not change database counts; no measurable API regression was observed against the previous 407–564 ms range.
- `unverified` P50/P95 distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

## Baseline — iteration 015

- `verified` Remote `/api/health` samples: 4.98–8.14 ms (three localhost samples).
- `verified` Remote `/api/stories?section=latest&limit=20` samples: 422–454 ms (three localhost samples).
- `verified` Remote uvicorn RSS after controlled restart: 111,104 KiB (approximately 108.5 MiB).
- `verified` Alias/predicate matching is local deterministic string work; no provider call or source request was added. No material latency change was observed against the iteration 014 range.
- `unverified` P50/P95 distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

## Observation — iteration 017

- `verified` Remote `/api/health` samples: 21.96–28.16 ms (three localhost samples at 03:16Z).
- `verified` Remote `/api/stories?section=latest&limit=20` samples: 437.30–601.27 ms (three localhost samples at 03:16Z).
- `verified` Remote uvicorn RSS: 110,884 KiB (approximately 108.3 MiB) at 03:17Z.
- `verified` NewsOnF1 backoff adds no code-path work per request; it reduces opportunities for a blocking 20.6s failed source read. Long-run scheduler latency and coverage impact remain unmeasured.

## Observation — iteration 018

- `verified` Post-deploy remote `/api/health` samples: 14.64–15.41 ms (five localhost samples at 03:30Z), versus the pre-deploy 19.27–24.37 ms sample range.
- `verified` Post-deploy remote `/api/stories?section=latest&limit=20` samples: 428.55–518.86 ms (five localhost samples at 03:30Z), versus the pre-deploy 431.83–467.47 ms range; this small sample does not establish a regression.
- `verified` Remote uvicorn RSS: 107,532 KiB (approximately 105.0 MiB) at 03:31Z.
- `verified` Japanese alias/predicate matching is local deterministic work; no source request, provider call, or schema change was added. Long-run latency and scheduler distributions remain unmeasured.

## Observation — iteration 019

- `verified` Post-deploy remote `/api/health` samples: 4.31–38.24 ms (five localhost samples; median 4.41 ms).
- `verified` Post-deploy remote `/api/stories?section=latest&limit=20` samples: 420.05–593.42 ms (five localhost samples; median 426.90 ms).
- `verified` The freshness instrumentation adds only in-memory counters and response fields; no source request, provider call, database write, or polling cadence changed. The small sample does not establish a latency regression or distribution.
- `unverified` P50/P95 distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

## Observation — iteration 020

- `verified` Post-deploy remote `/api/health` samples: 4.04–5.36 ms (five localhost samples; median 4.42 ms).
- `verified` Post-deploy remote `/api/stories?section=latest&limit=20` samples: 418.96–594.93 ms (five localhost samples; median 439.48 ms).
- `verified` The `f1-analysis` interval change adds no per-request work and reduced only the source's scheduling opportunities; no database or provider path changed. This sample does not establish a latency regression.
- `unverified` P50/P95 distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

## Observation — iteration 021

- `verified` Post-deploy remote `/api/health` samples: 4.05–38.18 ms (12 samples; median 4.61 ms, one cold/contended first sample).
- `verified` Post-deploy remote `/api/stories?section=latest&limit=20` samples: 420.19–512.13 ms (12 samples; median 429.31 ms), versus the 429.16 ms five-sample baseline.
- `verified` Read-time ranking adds a bounded arithmetic lookup per Story and no database, source, or provider request; the stabilized sample does not show a latency regression.
- `unverified` P50/P95 long-run distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and memory trend.

## Observation — iteration 022

- `verified` Remote `/api/health` samples after restart: 5.73–53.48 ms (6 samples; median 6.26 ms, one cold sample).
- `verified` Remote `/api/stories?section=latest&limit=20` samples: 425.67–482.00 ms (6 samples; median 432.53 ms), close to the iteration 021 429.31 ms median; this small sample does not establish a regression.
- `verified` The broadcaster-brand guard is an in-memory string check and adds no source, database, or provider request. Long-run latency and memory distributions remain unmeasured.

## Observation — iteration 023

- `verified` Remote `/api/health` samples after restart: 4.27–5.01 ms (five samples; median 4.84 ms), versus the iteration 022 6.26 ms median sample with a cold outlier.
- `verified` Remote `/api/stories?section=today&limit=20` samples: 432.23–518.63 ms (five samples; median 441.78 ms). This small sample does not establish a regression.
- `verified` The promotion guard is one bounded in-memory marker check and a score multiplication; it adds no source, database, provider, or frontend request. Long-run distributions remain unmeasured.

## Observation — iteration 024

- `verified` The initial body-language implementation scanned full stored bodies on API display and raised the first five-request Today median above the iteration 023 sample. A 256-character write-time sample plus a metadata-first display short-circuit removed the historical full-body scan from list responses.
- `verified` Final remote `/api/stories?section=today&limit=20` samples: 446.16–524.06 ms (20 sequential localhost requests; median 451.79 ms, p90 516.70 ms), versus 441.78 ms in iteration 023. This small sample does not establish a material regression.
- `verified` The guard adds no source, database, provider, or frontend request. Health remained a few milliseconds in the post-restart checks.
- `unverified` P50/P95 long-run distributions, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and memory trend.

## Observation — iteration 025

- `verified` A broad historic title reparse raised remote Today/Latest latency to about 1.4 s median and was rejected. The final implementation gates reparsing before entity extraction to four measured phrase families.
- `verified` Final remote `/api/stories` samples: Today median 463.22 ms (p90 524.28 ms) and Latest median 460.48 ms (p90 474.74 ms), after stabilization; no material regression versus the prior ~452/~460 ms path was established.
- `verified` The phrase gate adds no source, database, provider, or frontend request; health remained roughly 4–7 ms in the final checks.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

- `verified` Final post-report runtime remained responsive and active; Twikit poll latency was 9,783 ms with healthy primary, 367 observed tweets, 2 new, and zero fallback. This is an upstream monitor signal, not a performance regression attributed to the headline branch.

## Observation — iteration 035

- `verified` The exact Italian GP schedule branch and display gate are bounded string checks; they add no source request, provider call, schema change, database query, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 487.65 ms, Latest 486.56 ms, and Developing 486.78 ms medians. Compared with the same-round pre-deploy 488.26/486.22/486.73 ms sample, the small variance is scheduler-contended and does not establish a material regression.
- `verified` Service stayed active and `/api/health` stayed responsive after restart; Twikit recovered healthy with a 2,016 ms poll, 184 observed tweets, 1 new, and zero fallback. No performance tuning was attempted.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 031

- `verified` The new branch and display gate are bounded string checks; they add no source request, provider call, schema change, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 488.29 ms, Latest 488.09 ms, and Developing 492.65 ms medians after deployment. Compared with the prior 476.580/469.531/476.911 ms sample, this small scheduler-contended increase does not establish a material regression.
- `verified` Service restart recovered; Twikit primary was healthy with zero fallback at the final check, although the observed poll latency was 16,726 ms and remains a monitoring signal.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 032

- `verified` The new Pirelli/Alonso branch and display gate are bounded string checks; they add no source request, provider call, schema change, database query, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 473.76 ms, Latest 472.20 ms, and Developing 472.47 ms medians. This was faster than the prior 522.13/493.67/482.65 ms sample but remains scheduler-contended and does not prove a code-level latency improvement.
- `verified` The service stayed active and `/api/health` stayed responsive after restart; Twikit had one timeout and no fallback in the final snapshot. This is an upstream monitor signal, not a headline-code regression.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 026

- `verified` The new matching guard runs in-memory during candidate classification and adds no API serialization, source, database, provider, or frontend request. Remote Today/Latest list samples after deployment were 484.05/489.63 ms medians (10 requests each), versus the prior iteration's approximately 463/460 ms samples; this small scheduler-contended sample does not establish a material regression.
- `verified` Remote `/api/health` remained responsive and the service restart recovered normally; Twikit poll latency varied with the live upstream (about 1.8–4.0 s) while primary health stayed healthy and fallback stayed zero.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 027

- `verified` The accident/pit headline guard is local deterministic string work; it adds no source request, database query, provider call, or API payload field.
- `verified` Post-deploy remote `/api/stories?section=today&limit=20` median was 475.41 ms and Latest was 471.53 ms (six sequential requests each). This scheduler-contended sample does not establish a material regression versus the prior ~463/460 ms samples.
- `verified` The service restart recovered; Twikit primary was healthy with a 4,580 ms poll, 97 items, and zero fallback at the final health check.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 028

- `verified` The new phrase branch and display gate are bounded string checks; they add no source, database, provider, or frontend request.
- `verified` Six sequential remote localhost requests after deployment measured Today 468.03 ms, Latest 471.56 ms, and Developing 465.52 ms medians. The sample stayed within the prior ~0.46–0.48 s range; no material regression was established.
- `verified` Service restart recovered; Twikit primary was healthy with a 3,340 ms poll, 97 items, and zero fallback at the final health check.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 029

- `verified` The two Norris phrase branches and display gate are bounded string checks; they add no source request, database query, provider call, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 471.492 ms, Latest 470.923 ms, and Developing 466.325 ms medians. The sample stayed within the existing ~0.46–0.48 s range; no material regression was established.
- `verified` Service restart recovered after the scheduler's initial warm-up; final health was responsive and Twikit primary was healthy with a 4,571 ms poll and zero fallback.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 030

- `verified` The Lawson guard performs one title entity parse only inside an already observed phrase branch; it adds no source request, provider call, schema change, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 476.580 ms, Latest 469.531 ms, and Developing 476.911 ms medians. The sample stayed within the existing ~0.46–0.48 s range; no material regression was established.
- `verified` Service restart recovered; Twikit primary was healthy with a 4,036 ms poll and zero fallback at the final runtime check.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 033

- `verified` The exact Audi branch and display gate are bounded string checks; they add no source request, provider call, schema change, database query, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 482.62 ms, Latest 479.12 ms, and Developing 475.18 ms medians. The small change versus iteration 032 remains scheduler-contended and is not attributed to the title branch.
- `verified` Service stayed active and `/api/health` stayed responsive; Twikit recovered healthy with a 11,037 ms poll, 93 observed tweets, zero new, and zero fallback. Source health fluctuated during the window, so no performance tuning was attempted.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.
- `verified` Final post-report runtime recheck remained responsive with Twikit healthy at 186 observed tweets and two direct reads; no latency or fallback regression was observed after the Audi deployment.

## Observation — iteration 034

- `verified` The exact Ralf branch and display gate are bounded string checks; they add no source request, provider call, schema change, database query, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 488.98 ms, Latest 484.26 ms, and Developing 483.41 ms medians. Compared with the same-round pre-deploy 482.79/482.46/483.00 ms sample, the small increase is scheduler-contended and does not establish a material regression.
- `verified` Service stayed active and `/api/health` stayed responsive after restart; Twikit recovered healthy with a 5,577 ms poll, 91 observed tweets, zero new, and zero fallback. No performance tuning was attempted.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.

## Observation — iteration 036

- `verified` The exact Red Bull chemistry branch and display gate are bounded string checks; they add no source request, provider call, schema change, database query, or API payload field.
- `verified` Six sequential remote localhost requests measured Today 494.31 ms, Latest 489.38 ms, and Developing 484.49 ms medians after deployment. This scheduler-contended sample is not attributed to the title branch and does not establish a material regression.
- `verified` Service stayed active and `/api/health` stayed responsive after restart; Twikit recovered healthy with a 5,191 ms poll, 92 observed tweets, zero new, and zero fallback. No performance tuning was attempted.
- `unverified` Long-run latency distributions, scheduler-cycle duration, browser load metrics, bundle size, memory trend, and complete List freshness remain unmeasured.
- `verified` Final stopped-round runtime remained responsive with service active and `/api/health` `ok`; the scheduler window reported a 7,972 ms Twikit poll with 644 observed tweets, 3 new, and zero fallback. No code-level latency conclusion is drawn from the rolling database/API activity.
- `verified` Final handoff check remained responsive; the latest scheduler window reported a 7,449 ms Twikit poll with 735 observed tweets, 5 new, and zero fallback. This is observational and not attributed to the headline branch.
