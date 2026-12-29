# Local BLACKBOX interoperability

Use this optional service to test synthetic clients against the shared semantic engine and a separate text registry. Keep it on loopback with synthetic inputs. The hosted Studio, its candidate decisions and the production directory remain independent.

## Start and verify

Run from the repository root in a Python 3.11+ virtual environment. Supply four unique random bearer credentials through the process environment. The service rejects missing, repeated and malformed credentials. Each value must contain 32–512 printable non-space ASCII characters. Keep credentials out of source files, URLs and logs.

| Environment variable | Authority |
| --- | --- |
| `BLACKBOX_TOKEN` | Read the API, schema, drafts, audit and release |
| `BLACKBOX_DRAFT_TOKEN` | Submit a new text version |
| `BLACKBOX_REVIEW_TOKEN` | Approve or reject one version |
| `BLACKBOX_PUBLISH_TOKEN` | Publish one approved version |

For a disposable local exercise, generate independent values in the current shell. Real separation of duties requires separate operators and controlled distribution. A shared role token identifies a role only.

```bash
python -m pip install -r interop/requirements.txt
python -m pytest -q tests interop/tests
for role in BLACKBOX_TOKEN BLACKBOX_DRAFT_TOKEN BLACKBOX_REVIEW_TOKEN BLACKBOX_PUBLISH_TOKEN
do
  export "$role=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
done
python -m uvicorn interop.api:app --host 127.0.0.1 --port 8002 --no-proxy-headers
```

Replace the port as needed. Use a single local process. The service generates the packaged synthetic fixture at `build_state/interop/demo.sqlite` on first startup. It stores the registry separately at `build_state/interop/registry.sqlite`. Optional `BLACKBOX_DB` and `BLACKBOX_REGISTRY` overrides must point to distinct local files reserved for this demo. Protect the files with operating system permissions. SQLite history is durable across restarts and can be changed by a database administrator.

Every call needs `Authorization: Bearer <role credential>`. POST JSON with a content length of at most 32 KiB. Request and response headers support W3C `traceparent` version 00. Valid incoming trace IDs continue in the response, audit records, publication events and downstream NEO calls.

## Read synthetic metrics

Use the read credential for all calls here. See `GET /v1/about` for features and snapshot and `GET /openapi.json` for request schemas.

* `GET /v1/truths` and `GET /v1/truths/work.open_jobs` expose demo metadata without executable SQL. Candidates remain visible with their original status.
* `POST /v1/semantic/query` accepts an allowlisted metric and grain with optional filters, version and limit of 1–500 rows. Only the packaged `published_demo` contracts can run. A stale version returns HTTP 409.

```json
{"metric":"work.open_jobs","version":"1.0.0","grain":"aircraft","limit":5}
```

* `POST /graphql` accepts one read query, optional variables and operation name. It permits one call each to `truth` and `semantic`, at most 100 rows, depth 3, 32 fields, 200 tokens and 4,096 query characters. No fragments, introspection, mutations or subscriptions. See [the schema](reads.py).

```json
{"query":"{ truth(id:\"work.open_jobs\") { id status definition } semantic(metric:\"work.open_jobs\",limit:5) { snapshot rows { member value } } }"}
```

* To opt into local NEO read-through, set `NEO_URL` to an explicit HTTP origin such as `http://127.0.0.1:9002` and supply a separate `NEO_TOKEN` before startup. Only literal 127.0.0.1 or [::1] origins with a port are accepted. `POST /v1/ask` forwards only a synthetic question like `{"question":"How many jobs are open?"}` to NEO's `/v1/ask` using its own bearer credential. Redirects and environment proxies are disabled. Disabled routes return 404 and upstream errors return 502.

## Review and publish text

1. With the draft credential, send a new immutable version to `POST /v1/drafts`. Keep the returned draft `id` and `digest`. Synthetic provenance is required. FOCUS reader roles default to `["admin"]`.

   ```json
   {"truth_id":"work.open_jobs","version":"1.0.0","title":"Full fleet open jobs","definition":"Count synthetic jobs with open status across the full fleet.","evidence":"Synthetic fixture verification R1","roles":["admin"]}
   ```

2. Use the read credential for `GET /v1/drafts/{id}`. Inspect the full definition, evidence, roles and digest. A reviewer explicitly sends `{"decision":"approve","digest":"<digest>"}` or `{"decision":"reject","digest":"<digest>"}` to `POST /v1/drafts/{id}/review` with the review credential. Rejected drafts are terminal. Corrections require a new version.
3. After independent review, a publisher sends `{"digest":"<digest>"}` to `POST /v1/drafts/{id}/publish` with the publish credential. Duplicate, out-of-order, stale and wrong-digest transitions return 409. This transaction records the decision, updates the active text and adds a CloudEvent atomically.
4. Retrieve `GET /v1/knowledge` with the read credential. The `focus.knowledge.v1` file contains only the current published text per ID for site `FGI`. Verify the release before mounting it read-only as `FGI_KNOWLEDGE_FILE` in a matching synthetic FOCUS instance. The service never writes into FOCUS. Export limits are 2,000 entries and 4,000,000 bytes. The response starts with an empty definitions list.

No catalog candidate or `published_demo` entry automatically enters this registry. Text publications never change the executable metric, query plan, candidate decisions or the status returned by `/v1/truths/{truth_id}`. Treat all text as data. Keep SQL and instructions out of the knowledge feed.

## Audit and monitor

Read `GET /v1/audit?after=0&limit=100` for successful lifecycle transitions and `GET /v1/events?after=0&limit=100` for publication events. Each endpoint returns `{"data":[...],"meta":{"next":1,"more":false}}`. Use separate cursors, persist `meta.next` only after handling a page and pass it back as `after`. Pages contain up to 100 items. This service supports polling. Consumers handle retries and deduplicate CloudEvents by `source` and `id`.

The `blackbox.knowledge.published.v1` event includes the synthetic site, truth ID, version, digest and trace context. Fetch the controlled export separately to obtain the active text. A later publication may already have superseded the version in an older event.
