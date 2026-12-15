# Phase 13 — Technically verify candidates

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
For each candidate, establish a separate trusted read-only execution plan; never execute raw harvested SQL. Use parameter binding, approved views, dialect-aware allowlists, least-privilege database roles, timeouts, result caps, quotas and approved test snapshots. Validate source schema, key cardinality, permitted filters, freshness and expected units. No write or DDL.

## Required deliverables
Verification reports with query plan fingerprints, timestamps, identity class and redacted results; failures in review queue.

## Acceptance gate
Read-only controls independently enforced at database layer; reject unsafe statements, arbitrary identifiers and injection; timeouts and denied sources tested.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
