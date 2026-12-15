# BlackBox — workspace instructions

Build an independently operating, governed manufacturing intelligence platform. The public reference is entirely fictional. Real SQL, credentials, business definitions, schemas, query outputs and steering belong exclusively in the approved internal environment; do not upload them to public GitHub or unapproved LLM/cloud services. Do not circumvent access, retention or approval controls.

Start with prompt_build_series/00_MASTER_ORCHESTRATOR.md and manifest.json. Inspect all authorized workspace and organization steering/context; recursively inventory root SQL_reference/; discover available authorized MCP connections and source metadata. Use evidence, deterministic SQL parsing and LLM interpretation to propose candidate truths. Never treat the example schema, a report or LLM inference as an approved enterprise definition. Preserve provenance and conflicts.

Keep reference_implementation/ as a tested baseline. Build actual adapters, catalogs, contract registry, semantic engine, conventional APIs, MCP, graph and review UI in production/ within approved internal GitLab. No arbitrary SQL execution: use vetted read-only plans, parameter binding, database-enforced permissions, quotas, bounded outputs and audit. Separate development MCPs from runtime access; verify Posit and ACP feasibility independently. Draft-first, approval-gated publication. Human review and production deployment are separate gates.

Maintain persistent build_state/manifest.json and review_queue/ inside approved storage. Complete phases in dependency order, evidence tests and continue independent work. Never disable security or tests to unblock a phase. No automatic production release.

The expanded reference Studio includes twelve modules. Read prompt_build_series/STUDIO_ACCEPTANCE.md and docs/studio-v1.md; use them as mandatory UI, service, agent and developer-consumer requirements. Do not confuse a synthetic rule router with an enterprise LLM agent, REST tool adapter with MCP protocol, or an ACP simulation with a real Kiro session.

Read prompt_build_series/PERFORMANCE_ACCEPTANCE.md and GITLAB_RELEASE_ACCEPTANCE.md upfront. Manifest v3 has 26 phases; final audit 23 follows 24/25. Optimize interactive runtime rather than repeatedly invoking Kiro. Enforce scoped caches, bounded execution, versioned freshness, isolated offline processing and protected GitLab/Posit release gates. Never enable internal deployment before actual production code and reviewed gates exist.
