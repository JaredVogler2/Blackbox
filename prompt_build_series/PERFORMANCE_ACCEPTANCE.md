# Mandatory runtime and performance contract

Kiro builds and maintains persistent intelligence. No coding-agent or database discovery loop on routine interactive requests.

## Execution classes
1. Deterministic: authorized explicit intent → approved truth/version/scope → cached/materialized or optimized query → templated answer. No LLM.
2. LLM-assisted: bounded relevant retrieval and structured allowlisted plan → concurrent independent operations against pinned snapshot → grounded result. Budget model calls/tokens, clarify ambiguity and avoid unbounded retries.
3. Deep analysis: optional ACP/approved agent; bounded asynchronous job with progress, cancellation, checkpoints and result. Separate compute from serving; no arbitrary SQL or source writes.

## SLO proposals
p95 ms: truth lookup 50; catalog 100; cached semantic 200; uncached 1,000; bounded graph 2,000; cross-domain 5,000; routine NEO end-to-end 3,000; LLM-assisted NEO end-to-end 8,000. Deep analysis workload-dependent, first-progress budget. These are targets, not guarantees; agree measured internal baselines.

## Design/tests
- Versioned caches: canonical typed parameters, truth/plan/catalog release, source snapshot/as-of, tenant, role, effective row/column policy and verified principal where needed. Authorize before hit. Do not cache raw prompts, provider credentials or cross-user state. Test revocation, scope separation, stale source, version changes, misses, coalescing, TTL, memory limits, restart and failure. Multiworker shared cache only where approved; process-local demo is not enterprise auth.
- Exact aggregates: approved views/summary facts, defined grain and valid rollups, no non-additive double counting. Reconcile against source, atomically publish complete snapshot and metadata, refresh incrementally, expose as-of and stale status. No full refresh or LLM ingestion on interactive requests.
- Read optimization: plans, indexes, source pushdown, bounded pools, query timeouts, quotas and rows. SQLite demo uses bounded short-lived read-only connections; enterprise adapters need pooling and connection budgets.
- Graph: indexed adjacency, batch reads, cycles and bounded nodes/edges/wall time/output; choose graph/relational implementations on evidence. Aggregate screening and time-phased certificate supply/demand.
- Isolation: separate ingestion/refresh workers, warm interactive processes, backpressure/circuit breakers, propagated deadlines, streaming and cancellation. No unbounded queues. Size total connections and memory across Posit workers.
- Benchmarks: 6,000-job reference, ~150,000 active jobs/50 aircraft, representative authorized shape/edge counts, 1/10/25/50 users, cold/warm, hit/miss, diverse workloads and source failures, auth/network/provider latency, first useful response, p50/p95/p99, throughput/errors/memory. Measure end-to-end and internal stages. Record hardware/data/version.
- Release: absolute SLO gate and comparable-baseline regression gate; investigate >20% AND >20ms p95 deterioration; require owner-approved justified budget change. Fail errors, correctness/auth mismatch, freshness breach or missing evidence. Never sacrifice correctness for speed.

Reference: python -m performance.benchmarks; bash performance/run_http.sh; python -m performance.benchmarks --aircraft 50 --jobs 3000 --out build_state/performance/scale.json. These do not measure provider or enterprise network latency.