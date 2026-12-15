# Phase 14 — Reconciliation and golden tests

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Compare candidate calculations against authorized report snapshots for identical time, scope and grain; record tolerances and known discrepancies. Add invariant and property tests for aggregation conservation, non-additive measures, fanout, nulls, boundary dates, time zones, empty sets and duplicates. Distinguish technical pass from business approval.

## Required deliverables
Golden test registry, reproducible fixtures or protected references, reconciliation results, CI gates.

## Acceptance gate
Show at least one deliberately failing mismatch and one passing reference; rerun affected tests after a changed definition; no invented golden values.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
