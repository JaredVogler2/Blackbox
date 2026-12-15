# Phase 03 — Harvest authorized SQL references

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Recursively enumerate root SQL_reference/ including nested folders, explicitly approved report exports and query variants. Preserve bytes or authorized immutable references, path, checksum, dialect, report owner, refresh and source location. Do not execute discovered SQL. Identify multi-statement files, templating, stored procedures and parser gaps. Preserve failures and avoid secret logging. Never scrape newly restricted sources or circumvent access controls.

## Required deliverables
SQL manifest, raw-to-normalized mapping, classification of read/write/unknown, parser work queue and evidence links.

## Acceptance gate
Coverage report counts every eligible file including errors; duplicate files share hashes but preserve provenance; no discovered SQL has executed.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
