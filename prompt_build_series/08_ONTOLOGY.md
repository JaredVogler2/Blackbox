# Phase 08 — Manufacturing entity model

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Discover entity types, identifiers, temporal attributes and relationships from evidence. Start with aircraft/job/part/person/team/qualification only when present; map actual source keys and namespace. Model valid-time versus observed-time and ownership. Avoid person-level exposure without authorization.

## Required deliverables
Typed entity schema and logical identifiers, ontology versioning, mapping rules, sample synthetic graph.

## Acceptance gate
No synthetic identifiers become enterprise keys; entity resolution handles missing/duplicate keys and time-dependent mappings; schema validation passes.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
