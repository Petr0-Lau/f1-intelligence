# Performance

## Baseline — 2026-08-31

- `verified` API health endpoint: 3.867 ms from one localhost request.
- `verified` Today-story endpoint (`limit=20`): 105.092 ms from one localhost request.
- `verified` Backend service memory at observation: 79.6 MiB.
- `unverified` P50/P95 API latency, scheduler-cycle duration, source latency distribution, browser load metrics, bundle size, and long-run memory trend.

No performance change is justified by one sample. Collect a repeatable distribution before profiling or optimizing.
