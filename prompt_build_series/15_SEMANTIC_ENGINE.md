# Phase 15 — Reusable governed query execution

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Implement a single contract-driven execution service that accepts truth ID/version, grain, dimensions, typed filters, bounded time window, pagination and as-of semantics. Resolve only approved query templates/allowed joins, bind values, enforce identity/access, track lineage, freshness, version and truncation. Support additive and non-additive metrics explicitly; reject unsupported combinations. No free-form SQL endpoint.

## Required deliverables
Semantic service, typed models, adapter interface, error taxonomy, query budget and deterministic result envelopes.

## Acceptance gate
REST/MCP/local callers return equivalent results at identical snapshot and scope; unauthorized/candidate/version-mismatch cases fail closed; injection and grain regression tests pass.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Require typed consumer SDK, query execution metadata including truth version and snapshot, explicit non-additive measures, unknown/unsupported scopes, bounded cross-domain analysis and same-snapshot parity across all callers. The Studio API console must invoke this actual engine.

## Mandatory performance and GitLab requirements
Implement PERFORMANCE_ACCEPTANCE.md: canonical versioned scoped caches, authorization before lookup, optimized source pushdown, bounded DB pools and statement deadlines, exact materialized aggregates, freshness, independent query batches and telemetry. Measure cached and uncached latency; never weaken correctness.
