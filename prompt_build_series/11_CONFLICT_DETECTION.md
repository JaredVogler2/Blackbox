# Phase 11 — Detect divergent definitions

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Compare queries and context within each cluster for semantic differences, not just textual changes. Generate conflict records including affected reports, exact predicates/grain differences, evidence, possible explanations, tests, and a proposed owner. Distinguish intended scope differences from contradictions.

## Required deliverables
Conflict register, severity and dependency ranking, candidate resolution alternatives.

## Acceptance gate
Inject incompatible labor grain and rework filter examples; surface both; block authoritative publication while unresolved.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
