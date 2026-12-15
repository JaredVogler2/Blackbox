# Synthetic walkthrough
Start the server using README instructions. Truth Studio lists definitions and status, runs metric/grain requests, records evidence-based candidate review with revision checks, and traces downstream fictional jobs. Open /docs to inspect conventional and semantic APIs.

Example POST /v1/semantic/query:
```json
{"metric":"labor.rework.actual_hours","grain":"aircraft","filters":{"aircraft":"SIM-001"}}
```
The same metric is callable via MCP execute_truth. Query parameters are validated and bound. The planned-hours fact is at job grain, whereas labor is event grain; example_sql/fanout_bad.sql intentionally demonstrates duplication when directly joining a planned measure to many labor rows. Do not execute discovered SQL automatically. Candidate labor.rework.open_only illustrates a different status scope; review it in the UI and see that an approval note alone cannot make it executable.

Run the inventory CLI on example_sql/; inspect table, join, filter, group and normalized statement metadata. For scale, generate an alternate database with 10 aircraft × 4500 jobs (synthetic only) and record actual latency/memory before making performance claims.

A real deployment must not reuse demo identities, schemas or metric definitions. Supply your approved data and context to the internal build prompts.
