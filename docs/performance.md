# Reference performance engineering

The shared semantic engine compiles parameterized plans and caches results and bounded graph traversals with LRU/TTL/byte limits and single-flight coalescing. It validates contracts before cache access and keys by contract fingerprint, source file identity/change signature, synthetic scope and typed parameters. Source changes invalidate prior results conservatively. The public demo is a single synthetic scope, not enterprise authorization. Deterministic intent keys use a normalized question hash; provider credentials and raw question text are not cached. Explicit BYOK mode still calls the selected provider.

New indexes, read-only SQLite connections, bounded read concurrency and deadlines constrain execution. Graph traversal batches indexed outgoing-edge reads. /v1/studio/batch runs up to eight independent operations with a bounded executor; production must pin a consistent snapshot. /v1/studio/performance exposes aggregate worker-local cache counters and budgets, and REST responses include Server-Timing. NEO returns intent/execution timing. These are not distributed tracing or user-facing SLO guarantees.

## Precompute offline
```bash
python -m reference_implementation.db --db demo-perf.sqlite --aircraft 12 --jobs 500
python -m reference_implementation.materialized --db demo-perf.sqlite
```
Optional exact sidecar aggregates are bound to the source signature and contract hash and atomically replaced. Stale sidecars fall back to live SQL. Not generated on Vercel cold starts. In production use approved immutable source IDs and permission-aware shared caching, with incremental refresh. Recreate older synthetic databases.

## Benchmark and enforce
```bash
python -m pytest -q
python -m performance.validate_manifest
python -m performance.benchmarks --aircraft 12 --jobs 500
bash performance/run_http.sh
python -m performance.benchmarks --aircraft 50 --jobs 3000 --out build_state/performance/scale.json
```
Core measures p50/p95/p99, seed/precompute times, query plan, hardware/memory and cache counters. HTTP tests loopback at 1/10/25/50 concurrent users, checks returned values, reports throughput and errors, and fails on configured budget violation. Reports are CI artifacts. Cache bypass is not an OS cold start; HTTP benchmark does not call LLMs. No public load testing.

The 150k workload is synthetic, not actual production mix. Remeasure internal source/network/auth/model latency and cold starts. Phase 24 and the performance acceptance appendix are mandatory before production. Reference results are not a production guarantee.
