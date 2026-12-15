# Phase 01 — Infrastructure and access inventory

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Discover installed Kiro version/harness, operating system, Python, package mirror, GitLab CI runners, Posit Connect version/license, outbound network and available persistent databases. Enumerate configured MCP servers and tool metadata without reading secrets. Distinguish development-time tools from production-time connectivity. Ask administrators only for missing approvals; never infer permission from a successful connection.

## Required deliverables
Capability matrix with supported/unsupported/unverified status, source, owner, constraints and fallback. Record a deployment decision for each service.

## Acceptance gate
Prove local reference can run, document approved runtime identity and read-only sandbox options, and keep ACP disabled unless separately verified.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
