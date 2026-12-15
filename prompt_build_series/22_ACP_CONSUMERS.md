# Phase 22 — Optional ACP and downstream integration

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Demonstrate NEO/NEXUS-style consumers using REST and MCP without depending on ACP. Evaluate installed Kiro CLI ACP separately: JSON-RPC lifecycle, user authorization, process/session isolation, SSO, permissions, quotas, cancellation, logging, and runtime restrictions. Do not embed employee credentials or share one agent process among users. If ACP is not approved, use an approved agent/client alternative.

## Required deliverables
Example consumer, contract discovery flow, ACP feasibility matrix and conditional prototype or explicit blocker.

## Acceptance gate
Same scoped paraphrases resolve to same truth/version; user identity stays isolated; MCP-only consumer works if ACP unavailable.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Implement a NEO-style agent using authorized LLM planning, contract discovery and structured allowlisted operations. Support multi-step questions, tool execution traces (not hidden reasoning), citations/evidence, clarification, and conversational scope. Demonstrate independent coding agents discovering and using BlackBox, not just chatbot responses. Use the local ACP example only after compatibility verification; separately prove enterprise sign-in/session isolation/permissions if hosted. A simulation is not ACP verification.

## Mandatory performance and GitLab requirements
Use deterministic known-intent routing without LLM/ACP, bounded LLM planning for unfamiliar supported requests and deep ACP only for complex investigations. Measure first useful response, end-to-end latency, cache hit/miss, parallel operations, provider failures and cancellation.
