# Phase 21 — Approved deployment and runtime proof

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Inspect installed Connect documentation/version, supported Python/package mirror, API/MCP hosting, network egress, credential/SSO/service identity support and persistent database. Build separate deploy bundles and approved CI job definitions. Ensure base-path handling, health, secrets injection, audit, least privilege and rollback. No production deploy until authorized.

## Required deliverables
Deployment runbook, config templates without secrets, local/sandbox smoke test results and rollback plan; fallback approved internal compute for unsupported services.

## Acceptance gate
Verify API and MCP through approved staging identity, persistence across restart, cross-user isolation and source access; mark unknown or blocked capabilities.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Keep Vercel synthetic demo distinct from internal production. Prove deployed REST/MCP transport using independent client under approved identity and staging; validate secure secrets, persistent database, and source permissions. Do not put any production content into public Vercel.

## Mandatory performance and GitLab requirements
Use root .gitlab-ci.yml, .gitlab/ci/ and deployment/posit/ templates. Validate actual protected runner/environment configuration; prepare minimal checksum-verified bundles, warm processes, connection pools and isolated refresh/compute workers. Do not enable production until Phase 25 release gates are implemented and tested.
