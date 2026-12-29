# BLACKBOX — manufacturing intelligence reference

A runnable **synthetic-only** Python reference and 26-phase Kiro build playbook. **[Launch the expanded Intelligence Studio](https://blackbox-roan-zeta.vercel.app)** or read [Studio v1 scope and walkthrough](docs/studio-v1.md). All aircraft, jobs, labor, parts, mechanics, queries and business definitions in the demo are fictional. No enterprise systems are connected. This public repository is a template, not a production deployment.

## Run locally
Requires Python 3.11+.
```bash
python -m venv .venv
# activate your environment, then:
python -m pip install -r requirements.txt
python -m reference_implementation.db
python -m pytest -q
python -m uvicorn reference_implementation.api:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000/ for Truth Studio or http://127.0.0.1:8000/docs for OpenAPI. Use localhost only; the demo is intentionally unauthenticated. For a fresh database use a different --db path and set BLACKBOX_DB to the same path for API and MCP.

### Optional local interoperability API

The [loopback interoperability service](interop/README.md) runs independently of Studio. It provides authenticated synthetic REST and GraphQL reads, a separate approval workflow for FOCUS knowledge files, a durable CloudEvents feed and optional local NEO questions. The workflow publishes only reviewed synthetic text and leaves executable demo contracts unchanged.

### MCP and ingestion
```bash
python -m reference_implementation.mcp_server
# OR start Streamable HTTP on localhost:
python -m uvicorn reference_implementation.mcp_server:app --host 127.0.0.1 --port 8001
# MCP URL http://127.0.0.1:8001/mcp
python -m reference_implementation.discover reference_implementation/example_sql --out build_state/demo_sql.json
```
The MCP and REST interfaces share the exact same semantic engine. Discovery only parses SQL, it never executes it. The review UI saves candidate decisions, not publication. The expanded reference has 28 contracts (25 executable, three deliberately conflicting candidates), 28 SQL fixtures, 11 MCP tools, bounded dependency traversal, additional manufacturing domains and a deterministic generator (default local seed 10 aircraft × 100 jobs; full Studio 12 × 500). Use python -m uvicorn app:app --host 127.0.0.1 --port 8000 for the 12-module Studio. Recreate any older synthetic databases with a new path. Generate 45,000 jobs with --aircraft 10 --jobs 4500 --db large-demo.sqlite; that is a configurable workload, not a performance guarantee.

## Bring into approved internal Kiro
1. Copy the synthetic reference to your authorized internal GitLab workspace. Remove public remotes and configure organization-approved git policies. Never place actual data in this public repo.
2. Add approved existing SQL files recursively under root SQL_reference/. Add supplemental business context under context/ and retain applicable organization/project Kiro steering files. Configure existing authorized MCPs using local approved settings, not committed secrets.
3. Start a trusted workspace in the approved Kiro environment. Open prompt_build_series/00_MASTER_ORCHESTRATOR.md and tell Kiro: "Execute the BlackBox phase manifest autonomously in dependency order. Build production/ from authorized evidence. Run the reference tests first, maintain checkpoints, generate candidate contracts/APIs/MCP, and queue unresolved conflicts for me. Do not publish or deploy without approval."
4. Review proposed business truths in the generated review interface. Corrections must produce versioned diffs and retesting; published truth is a separate controlled release.

## Architecture
Reference DB + SQL evidence → shared typed semantic engine → REST/OpenAPI + Truth MCP → consumer apps. Candidate registry/review is distinct from execution. Production extends this with context ingestion, validated ontology and relationship contracts, independent runtime connectors, lineage graph, access enforcement, incremental indexing and approved deployment.

## Read more
- [Build playbook](prompt_build_series/00_MASTER_ORCHESTRATOR.md) and [manifest](prompt_build_series/manifest.json)
- [Architecture and scope](docs/architecture.md)
- [Posit and ACP deployment plan](deployment/README.md)
- [Kiro configuration](.kiro/README.md)
- [Reference walkthrough](docs/reference-walkthrough.md)

The reference includes an optional BYOK intent planner, actual MCP transport, development blueprint generator and a labeled ACP simulation plus local ACP example. No enterprise authentication, production persistence, full automated LLM SQL/context extraction, autonomous Kiro execution or verified enterprise ACP bridge is claimed. Those remain internal build phases. Follow the expanded [Studio acceptance matrix](prompt_build_series/STUDIO_ACCEPTANCE.md).

## Performance and internal GitLab release
See [performance engineering](docs/performance.md), [GitLab CI](.gitlab-ci.yml), [Posit release workflow](deployment/posit/README.md), [Phase 24](prompt_build_series/24_PERFORMANCE.md), [Phase 25](prompt_build_series/25_GITLAB_CICD.md). Follow manifest v3: phase 23 is final audit after 24 and 25. Internal deployment is disabled by default; no real release spec or credentials are present.
