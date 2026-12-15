# Phase 16 — Generate conventional and analytical APIs

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Identify entity lookup, metric, traversal, analytical and expensive asynchronous capabilities; reuse existing approved services when possible. Generate thin REST adapters around shared domain logic, not one API per raw query. Include resource limits, schema validation, consistent response metadata and authentication. Long-running jobs need durable queue and authorization, not unbounded requests.

## Required deliverables
FastAPI app(s), versioned schemas, graph/analytical operations, job lifecycle design where justified.

## Acceptance gate
Conventional and semantic operations agree on shared logic; bounded resource use; no duplicated SQL business definitions in handlers.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
