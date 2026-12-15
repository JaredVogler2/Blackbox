# Phase 06 — Deterministic SQL extraction

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Extend the reference SQLGlot inventory for observed dialects. Parse ASTs including CTEs, subqueries, aliases, temp tables and window functions. Extract lineage, grain, projections, predicates, joins, grouping, measures, casts and dependencies; classify unsupported constructs. Normalize structural fingerprints without changing semantic literals. Keep original evidence intact and do not execute untrusted SQL.

## Required deliverables
Typed SQL analysis records, per-dialect parser adapters, fingerprint index and parse diagnostics.

## Acceptance gate
Tests cover alias/whitespace equivalents, differing filters, null semantics, outer joins, dialect-specific syntax, malformed and multi-statement input; parse success never means read-safe.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
