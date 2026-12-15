# Phase 19 — Operational and lineage graphs

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Build separate logical entity graph and metadata lineage graph. Start with indexed relational edges or approved graph backend; choose based on measured scale. Track source→query→truth→API→consumer and task dependency edges. Provide bounded traversal, cycle handling, filtering, pagination and impact analysis. Benchmark realistic synthetic workloads, not claims about enterprise speed.

## Required deliverables
Graph adapters, traversal and impact APIs, lineage explorer and workload benchmark with p50/p95, memory, graph size and hardware.

## Acceptance gate
Test diamond, cycle and disconnected paths; verify no double counting; run representative workloads up to authorized synthetic target and report limits.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.

## Expanded Studio acceptance requirements
Preserve separate graph types. Implement visual node filtering, drilldown, bounded operational traversal, contract-to-source and contract-to-consumer lineage, with actual service-backed graph data. Support impact assessment when contracts or sources change.

## Mandatory performance and GitLab requirements
Profile indexed adjacency, batched reads and bounded traversal vs source aggregation at 150k jobs / 50 aircraft and representative edges. Cap nodes, edges, time and memory. No global traversal for routine questions.
