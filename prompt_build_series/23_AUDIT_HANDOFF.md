# Phase 23 — Final integrated test and operating model

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Run independent security, business correctness, performance and maintainability review. Check coverage of sources and candidates, unresolved conflicts, published approvals, data lineage, regression, deployment readiness and rollback. Document operational ownership, refresh cadence, monitoring, schema drift, incident response and change governance. Do not equate completed code with approved deployment.

## Required deliverables
Release readiness report, exact commands, test outputs, architecture diagrams, prioritized review queue, handoff and next build manifest.

## Acceptance gate
All required tests pass or explicit blockers recorded; evidence and release versions reproducible; no enterprise artifacts leave approved environment; business owner signs before authoritative publication.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Use STUDIO_ACCEPTANCE.md as a mandatory release checklist. Include live screenshots, recorded actual REST/MCP parity, LLM evaluation on approved test prompts, ACP feasibility evidence, review/audit gates, performance and operational ownership. Do not report production readiness if any essential gate remains unverified.

## Mandatory performance and GitLab requirements
Final audit follows 24/25. Require measured latency and regression evidence, CI Lint and actual internal pipeline, staging tests, approvals and rollback rehearsal. Report blockers rather than claiming deployment readiness.
