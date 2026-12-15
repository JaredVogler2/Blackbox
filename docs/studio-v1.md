# BlackBox Intelligence Studio — expanded synthetic reference

Live deployment: https://blackbox-roan-zeta.vercel.app

## Scope
The hosted reference is an executable synthetic environment: 12 aircraft, 6,000 jobs, 11 cataloged operational tables, 28 truth contracts (25 executable, 3 candidates), 28 SQL fixtures, 15 cataloged REST operations, 11 MCP tools. The dataset is regenerated deterministically in a temporary database on each worker. There is no enterprise connection.

## Module acceptance
- Overview: calculated counts and cross-domain exposure.
- Source catalog: live SQLite schema introspection and documented grain/cardinality.
- SQL intelligence: actual SQLGlot metadata and fingerprints, SQL evidence, three trusted reconciliation comparisons. It does not auto-execute raw SQL or implement unrestricted uploads. Cluster/evidence relationships are authored synthetic examples; production automated semantic clustering and LLM extraction remain build work.
- Truth registry: discover and inspect versions, aliases, evidence, allowed scopes and candidate status.
- Graph: clickable source-to-interface lineage and bounded operational dependency graph; graph data comes from the actual synthetic services.
- API studio: live REST and semantic execution. /docs and /openapi.json expose route schemas.
- MCP studio: real SDK-based stateless Streamable HTTP endpoint /mcp and local stdio server; the REST adapter is explicitly distinguished. Verify protocol initialization/list/call and parity; use examples/mcp_client.py to connect independently.
- NEO: deterministic supported alias/scope router, evidence and actual tool execution trace; optional bring-your-own-key provider mode proposes a structured plan using OpenAI Responses API or Anthropic Messages API. Keys are transmitted to this server only for the user-initiated request, then used against a fixed provider URL. The app does not persist/log them. Hosting/provider infrastructure may process requests; never enter an enterprise key or sensitive question. A provider plan is not SQL and must pass the same engine allowlists. Live paid-provider credentials were not used in automated tests. No unrestricted general-purpose assistant or multi-turn context resolution is claimed.
- Developer portal: reusable capability lookup and executable request blueprint, not an autonomous app generator.
- ACP lab: explicitly labeled demonstration of JSON-RPC envelopes wrapping a real BlackBox query; no actual Kiro CLI running on Vercel. examples/kiro_acp_client.py is a local compatibility example, not a tested enterprise bridge. It checks advertised capabilities, denies permission callbacks and needs an approved signed-in CLI.
- Review center: browser-local draft decisions with export; no server-side mutation. Local reference API also supports revisioned review records, but cannot publish.
- Build monitor: actual manifest, not live enterprise progress.

## Reproduce
Use Python 3.11+; install requirements.txt. For the complete Studio run:
```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
python -m pytest -q
```
In a separate terminal, for standalone local reference/MCP:
```bash
python -m reference_implementation.db --db studio-demo.sqlite --aircraft 12 --jobs 500
# Set BLACKBOX_DB=studio-demo.sqlite in the shell
python -m reference_implementation.mcp_server
```
Old generated SQLite databases must be recreated with the new schema. No real data in this demo.
```bash
python examples/consume.py
python examples/mcp_client.py --url https://blackbox-roan-zeta.vercel.app/mcp
# Local Kiro CLI only after approved installation/sign-in:
python examples/kiro_acp_client.py --enable --cwd /path/to/approved/workspace --mcp-url http://127.0.0.1:8001/mcp
```

## Limits
The exposure rule compares open job counts to ten times available mechanics by certificate; it is not a capacity forecast or probability of delay. No enterprise authentication, durable shared governance, production source adapters, automatic LLM extraction from actual SQL/context, autonomous app deployment or centrally hosted ACP is represented as complete. The internal prompt series requires those capabilities, contingent on approvals and runtime feasibility. This synthetic reference is intentionally safe for public hosting.
