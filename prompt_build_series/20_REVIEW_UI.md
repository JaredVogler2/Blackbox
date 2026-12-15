# Phase 20 — Visual governance and correction workspace

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Build a light, intuitive admin UI with searchable catalogs, source completeness, conflict severity, evidence comparison, lineage graph, candidate definitions, test results, review history and approval queue. Allow approve/revise/reject/split/merge proposals; require role checks and evidence, optimistic locking, immutable audit history. Corrections generate affected-contract diffs and retests, never silently overwrite published definitions.

## Required deliverables
Responsive dashboard, review workflow, before/after diff, access-aware evidence views and acceptance screenshots using synthetic data only.

## Acceptance gate
Exercise reviewer and unauthorized roles, stale revision, missing evidence, downstream impact and failure handling; candidates cannot self-publish.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Implement the complete twelve-module Intelligence Studio according to STUDIO_ACCEPTANCE.md. All metrics and graphs must reflect actual approved data or labeled synthetic fixtures. Provide review decisions, export, correction diff, test status, and role-gated publication. Integrate NEO playground, API/MCP consoles, developer portal and build monitor.
