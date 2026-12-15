# Phase 18 — Build discoverable MCP service

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Build typed MCP tools search_truths, get_truth_definition, execute_truth, find_existing_api, get_lineage and bounded graph/analytical operations using the same engine. Expose only authorized catalog records. Test stdio first and Streamable HTTP where approved. Respect MCP protocol negotiation and transport auth; no unrestricted SQL tool. Avoid one tool per truth.

## Required deliverables
MCP server, client example, tool schema inventory, parity tests and runtime identity design.

## Acceptance gate
An independent client initializes/lists/calls tools, checks same result as REST, tests rejected candidate/unauthorized access and bounded responses.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
