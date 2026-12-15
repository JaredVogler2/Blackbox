# Phase 25 — Internal GitLab CI/CD, Posit deployment and governance

## Mandatory inputs
Read GITLAB_RELEASE_ACCEPTANCE.md, .gitlab-ci.yml, .gitlab/ci/, deployment/posit/ and authorized organizational GitLab/Kiro governance. Inspect installed versions/tier, runners, branch/environment protections, artifact controls, approved mirrors, Connect version, identities and permissions.

## Execute
- Adapt executable synthetic pipeline to internal GitLab and validate with CI Lint. Add production merge request gates for truth schema, provenance, conflict checks, integration, authorization, API compatibility, independent MCP parity, NEO evaluation, security, dependency impact and performance. Require CODEOWNERS and qualified reviewers. Separate truth approval from deployment approval.
- Use pinned approved runner images/dependencies, protected environment-scoped credentials, explicit minimal allowlisted bundles from reviewed commits, checksums and reproducible release manifests. Distinguish draft registry changes from published truths. Never export enterprise SQL/context/raw data.
- Configure separate staging/production Posit API and MCP identities. Use release helper as starting point; implement actual readiness, independent MCP init/list/call, parity, user permission denials, freshness, load and cancellation tests before production. No automatic deployment without approval. Keep services independently deployable and compatible.
- Persist Phase 24 performance evidence and comparable last-approved baseline; make latency, freshness, errors and correctness regressions block release. Document owner-approved budget changes.
- Set up authorized controlled GitLab Pages documentation, searchable versioned API/catalog/SDK and steering references, change-impact notices and Teams release notifications without protected data or webhook credentials. Align existing steering sync/hooks.
- Persist deployment records, last approved artifacts/GUIDs and rollback/redeploy playbook, post-release smoke, migration compatibility and recovery rehearsal. Sequential API/MCP updates are not atomic.

## Deliverables
CI YAML and CI Lint results, actual required gates and ownership settings, protected variable names checklist, reviewed artifact manifest, staging/prod runbooks and rollback test, approved docs/notification jobs, deployment and latency evidence.

## Acceptance gate
Synthetic MR runs without secrets; deliberately bad contract or performance regression blocks release. Approved staging demonstrates real auth, permission denials, independent MCP/API parity, load and freshness. Verify protected production cannot execute on unprotected branches, missing spec/credentials/evidence fails closed, distinct staging/prod targets. Record actual GitLab pipeline run and approvals. No production deployment claim without evidence.

## Completion
Record run links, approval and artifact references, blockers and next actions. Final Phase 23 requires 24 and 25.