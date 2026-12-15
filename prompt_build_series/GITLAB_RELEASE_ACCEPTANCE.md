# Mandatory GitLab and release contract

Read deployment/posit/README.md and root GitLab CI. Reference pipeline runs synthetic validation without protected credentials. Internal release is opt-in, protected default-branch-only and manual; fails without reviewed bundle/setup. Extend before enabling.

1. Adopt approved internal GitLab runners, protected branches/environments, required successful pipelines, reviewers/CODEOWNERS and permitted deployers. Verify installed tier and CI Lint. Manual jobs alone are not authorization.
2. Separate build, correctness/security, performance, package, staging, verification, production and post-deploy verification. Commit-bound artifacts; publish truth only after reconciliation and approval. Include source drift and compatibility gates.
3. Explicit allowlist/checksums, pinned mirror, environment-scoped secrets/identity. No public remote, credential disclosure, raw data/reference/context export or broad bundle.
4. Posit: distinct protected staging/prod content GUIDs, runtime identities, approved persistent registry/cache and independent source adapters. Verify CLI, auth, health/version; independent MCP calls, REST parity, permissions, freshness, actual load and recovery. ACP optional and separately authorized.
5. Protected production approval and separate truth approval; compatible sequential service rollout; rollback to last approved artifact and DB compatibility. Rehearse.
6. Approved GitLab Pages/Teams: versioned sanitized docs, access controls, webhook notifications and change-impact/version IDs. No sensitive payloads or source access expansion.
7. Store restricted CI/release/baseline evidence; compare only like workloads on comparable hardware. Distinguish reference and production CI.
8. No release absent production-specific tests/approvals, uncertain target or failed performance. Phase 23 reports actual observed run and approvals.