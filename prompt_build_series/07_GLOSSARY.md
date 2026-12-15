# Phase 07 — Business vocabulary normalization

## Required inputs
Read AGENTS.md and applicable Kiro steering. Inspect the reference implementation and relevant prior phase artifacts recorded in build_state/manifest.json. Use authorized context files, root SQL_reference/ and available MCP connections where relevant; inventory gaps instead of inventing evidence.

## Execute
Cross-reference extracted SQL, report titles and context evidence. Use LLM structured output to propose terms, synonyms, acronym expansion, scope qualifiers, units, exclusions and ambiguous terms. Batch by domain with cached evidence; distinguish synonym from related concept and never resolve contradictions by majority vote.

## Required deliverables
Versioned glossary and intent examples, evidence IDs, confidence rationale, ambiguity queue.

## Acceptance gate
Equivalent paraphrases map to the same candidate only when scope matches; ambiguous labor/remaining/actual terminology requests clarification or returns alternatives.

## Completion protocol
Run targeted tests and record exact commands, outputs, source/evidence references, changed paths and unresolved risks. Update build_state/manifest.json and the review queue. Mark passed only if the gate is evidenced; mark blocked with reason and next action otherwise. Proceed with independent phases where safe. Do not publish enterprise truth, push outside approved GitLab or deploy production without explicit approval.
