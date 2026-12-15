# Phase 17 — Publish machine-readable capability inventory

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Generate OpenAPI from typed routes, catalog operation IDs, truth IDs, versions, examples, ownership, deprecation, required scopes, input/output schemas and freshness. Separate draft and published capabilities. Generate human-readable docs from same source; flag broken references and stale contracts.

## Required deliverables
OpenAPI artifact, endpoint inventory, schema diff checks and consumer onboarding docs.

## Acceptance gate
OpenAPI validates; generated examples execute against synthetic sandbox; breaking changes require version bump and review; no sensitive schema exposed to unauthorized callers.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Build the developer portal and runnable consumer integration blueprint. Resolve feature request into existing truth, API, MCP tool, version, grain, parameter schema, test expectations, and source evidence. Return needs-scope when no approved capability matches; never generate an unverified SQL path.
