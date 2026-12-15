# Phase 05 — Database, report and API inventory

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Use authorized metadata endpoints/MCPs to inspect schema names, types, keys, row grain, freshness and data ownership; use bounded sampling only when approved. Import OpenAPI documents and report-to-query associations. Map physical identities to logical sources without guessing joins. Record dialect, driver and execution identity.

## Required deliverables
Source/table/column/API/report catalogs, freshness and authorization metadata, adapter stubs for unavailable sources.

## Acceptance gate
Validate known keys and nullability against metadata; demonstrate unavailable source handling and distinguish declared from observed cardinality.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
