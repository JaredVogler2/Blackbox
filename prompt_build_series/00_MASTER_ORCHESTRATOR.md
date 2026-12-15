# Phase 00 — Autonomous orchestration

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Read AGENTS.md, all applicable steering, the reference implementation, this entire phase series and the build manifest. Run the reference tests first; record environment differences. Treat the reference as an executable pattern, never a source of real definitions. Create a persistent dependency-aware phase runner/status ledger; split work into bounded batches with checkpoints. Use approved MCP tools for discovery; ask only for mandatory authorization or unresolved decisions that block safe progress. Continue independent work and enqueue conflicts.

## Required deliverables
A phase ledger with statuses pending/running/passed/blocked, inputs, evidence hashes, tool observations, commits, tests, next action and blockers. Produce a plan mapping phases to packages and interfaces.

## Acceptance gate
Resume from a saved checkpoint without repeating completed unchanged work; simulate one blocked phase and show independent phases can progress; no real data in public GitHub.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Read STUDIO_ACCEPTANCE.md and docs/studio-v1.md in addition to the manifest. Run the full expanded Studio (app.py), inspect all twelve modules and exercise example REST/MCP consumers. Maintain an explicit implementation matrix for every module. The public example is synthetic only; do not treat its contract values, filenames, or data definitions as enterprise evidence.

## Mandatory performance and GitLab requirements
The build has 26 phases, in dependency order rather than filename order. Read PERFORMANCE_ACCEPTANCE.md and GITLAB_RELEASE_ACCEPTANCE.md upfront; apply during phases 15–22 and run formal gates in 24/25 before Phase 23. Root .gitlab-ci.yml is executable reference CI, not evidence of an actual internal run.
