# Phase 09 — Join and cardinality verification

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Infer candidate joins from keys, SQL and context. Validate uniqueness, nulls, orphan rates and fanout using approved bounded read-only checks. Specify bridge tables, effective dates, attribution rules and aggregation grain. Never join facts at incompatible grains without separately aggregating.

## Required deliverables
Relationship contracts and allowed join paths, evidence and cardinality results, rejected joins.

## Acceptance gate
Deliberately duplicate a many-side fact and show labor totals are invariant under approved plans; reject unsupported joins and ambiguous attribution.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
