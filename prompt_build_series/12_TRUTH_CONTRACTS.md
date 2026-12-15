# Phase 12 — Generate draft business contracts

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Generate schema-validated contracts with stable IDs, version, definition, unit, grain, dimensions, temporal semantics, aggregation, null policy, join paths, allowed filters, parameter schema, approved source refs, query template IDs, expected tests, provenance, owners, status, access scope and review requirements. Auto-generate only drafts. Preserve scope variants as separate IDs when warranted.

## Required deliverables
Contract schemas and registry, candidate contracts, evidence mappings, versioning policy and maturity transitions T0–T5.

## Acceptance gate
Invalid contracts rejected; no candidate executes on production endpoint; all candidates trace to evidence and uncertainties.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
