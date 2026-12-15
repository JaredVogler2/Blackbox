# Deployment — internal staging only, after approval

Current public Connect documentation describes deploying custom MCP apps via FastAPI mode: https://docs.posit.co/connect/user/mcp-servers/ . Confirm your installed version, license, package mirror, network reachability, service identity, delegation/SSO and permission enforcement before choosing deployment. The public demo is unauthenticated; do NOT publish it to shared Connect as-is.

Suggested production bundles: admin UI and semantic REST app; separately hosted MCP Streamable HTTP app; scheduled authorized metadata ingestion; external approved persistent registry DB. Validate reverse-proxy/base-path behavior and MCP transport lifecycle. Use separate identities and permissions as appropriate; user-scoped row/column policies, audit and result budgets are mandatory.

Illustrative commands for approved staging, ONLY after production authentication and adapters have been implemented:
```bash
posit connect deploy fastapi -n blackbox-api --entrypoint production.api:app ./
posit connect deploy fastapi -n blackbox-mcp --entrypoint production.mcp_server:app ./
```
These production entrypoints are not implemented in the public reference. Verify actual installed CLI syntax and use a minimal sanitized bundle, never the entire workspace with restricted inputs. Store secrets in approved runtime secret mechanisms; pin dependencies using approved lock files.

ACP is optional. https://kiro.dev/docs/cli/acp/ documents Kiro CLI ACP over stdin/stdout JSON-RPC. Validate installed CLI, authorized identities, per-user isolated processes/session routing, permission callbacks, cancellation, limits and SSO. Do not put a CLI executable in a browser or share one logged-in session. Use REST/MCP consumers if hosting ACP is blocked. Never silently replace enterprise auth with a personal key.

Staging smoke checklist: independent identity tests; denied source; MCP initialize/list/call; API parity; timeout/truncation; persistence after restart; rollback; audit; source drift; approved release signoff.
