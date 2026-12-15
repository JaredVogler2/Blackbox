# Phase 24 — Performance engineering and runtime architecture

## Mandatory inputs
Read PERFORMANCE_ACCEPTANCE.md and performance/budgets.json before implementing phases 15–22. Inspect authorized source systems, infrastructure, query plans, data access and refresh policies. Do not infer production speeds from synthetic results.

## Execute
- Separate offline ingestion, context retrieval/indexing, semantic extraction, refresh and compilation from interactive execution. Persist approved truth contracts and indexes; never reload steering, discover MCP tools, or write fresh SQL for routine questions.
- Use deterministic intent resolution first; bounded LLM planning only where required; ACP/deep investigation for genuinely complex work. Retrieve small relevant evidence, parallelize independent operations, preserve scope, stream useful results, return explicit progress/timeout/partial status. Never guess.
- Push down aggregation; inspect execution plans, index validated join/filter keys, bind values, configure approved read-only identities, pooled connections and statement deadlines. Benchmark before choosing graph/distributed infrastructure.
- Implement versioned snapshots, exact materialized aggregates, incremental refresh/CDC where permitted, invalidation on truth/schema/access/source revision and permission-aware caching. Authorize before cache access. Include timestamps and freshness.
- Build bounded graph adjacency and relational indexes, incremental updates, filtered traversal and targeted precomputation. Aggregate certification supply/demand before drilling into individual jobs. Include time-phased capacity when warranted.
- Isolate interactive serving from ingestion and expensive analysis. Bound queues, worker concurrency, memory, connections, rows, graph nodes/edges, tool calls and tokens. Handle cancellation, backpressure, rate limits, source failures, cold starts and stale data.
- Instrument queue, auth, intent, retrieval, compilation, source execution, serialization, model and end-to-end latency; report p50/p95/p99, throughput, errors, cache statistics, freshness and first useful response. Tune Posit worker settings with administrators.
- Benchmark approximately 150,000 active jobs / 50 aircraft, representative authorized relationship distributions and millions of data points where applicable; varied intents, skewed workloads and 1/10/25/50 concurrent users. Record hardware, source version, size, cold/warm, hit/miss and provider latency. Compare to last approved comparable baseline; investigate regressions rather than relaxing thresholds.

## Deliverables
Runtime design, benchmark scripts and artifacts, SLO budgets, cache/materialization/refresh service, optimized plans, concurrency and instrumentation, capacity model, runbook, measured latency and blockers.

## Acceptance gate
Correctness, authorization, source freshness and invalidation tests pass before timing results count. Run performance/budgets.json targets and prove release gates in CI. Record any missed target, bottleneck, mitigation, owner and approved revised SLO. No synthetic result or provider-free router benchmark is a production LLM guarantee.

## Completion
Record commit, source version, commands, artifact paths, results and blockers in phase ledger. Phase 23 final audit cannot pass without 24 and 25.