# Phase 10 — Intent and structural clustering

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Combine AST fingerprints, glossary tags, evidence retrieval and approved LLM interpretation to cluster candidate queries. Record differing time windows, status, charge categories, filters, units, attribution and grain. Treat semantically equivalent SQL as a hypothesis until reconciled; preserve all original queries.

## Required deliverables
Cluster IDs, members, representative patterns, scope variants, similarity rationale and incremental update logic.

## Acceptance gate
Equivalent alias changes cluster; different filters remain variants; no distinct definitions silently merge; reproducibility and audit evidence retained.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
