"""Local ASGI checks for the optional interop application. No live requests."""

import json
import secrets
import sqlite3

import httpx
import pytest
from fastapi.testclient import TestClient

from interop.api import VARS, create_app
from reference_implementation.db import seed

LOCAL = ("127.0.0.1", 8300)
TRACE = "00-0123456789abcdef0123456789abcdef-1111111111111111-01"
DRAFT = {
    "truth_id": "work.open_jobs",
    "version": "1.0.0",
    "definition": "Count synthetic jobs with open status across the full fleet.",
    "evidence": "Synthetic fixture verification R1",
    "title": "Full fleet open jobs",
    "roles": ["admin"],
}


@pytest.fixture
def auth(monkeypatch, tmp_path):
    source = tmp_path / "source.sqlite"
    seed(source, 2, 10)
    monkeypatch.setenv("BLACKBOX_DB", str(source))
    monkeypatch.setenv("BLACKBOX_REGISTRY", str(tmp_path / "registry.sqlite"))
    monkeypatch.delenv("NEO_URL", raising=False)
    headers = {}
    for role, name in VARS.items():
        token = secrets.token_urlsafe(36)
        monkeypatch.setenv(name, token)
        headers[role] = {"Authorization": f"Bearer {token}"}
    return headers


@pytest.fixture
def client(auth):
    with TestClient(create_app(), client=LOCAL, headers=auth["read"]) as api:
        yield api


def test_startup_rejects_missing_reused_secrets_or_unsafe_origin(auth, monkeypatch):
    for value in ("", "too-short", auth["read"]["Authorization"].split()[1]):
        monkeypatch.setenv("BLACKBOX_REVIEW_TOKEN", value)
        with pytest.raises(RuntimeError, match="distinct"), TestClient(create_app(), client=LOCAL):
            pass
    monkeypatch.setenv("NEO_URL", "http://example.invalid:3000")
    with pytest.raises(RuntimeError, match="loopback"), TestClient(create_app(), client=LOCAL):
        pass


def test_access_guards_and_limits(auth, client):
    with TestClient(create_app(), client=("192.0.2.1", 9231)) as remote:
        assert remote.get("/v1/about", headers=auth["read"]).status_code == 403
    for route in ("/v1/about", "/v1/audit", "/v1/events", "/v1/knowledge", "/openapi.json"):
        assert client.get(route, headers={"Authorization": ""}).status_code == 401
        assert client.get(route, headers=auth["publish"]).status_code == 403
    assert client.post("/v1/drafts", json=DRAFT).status_code == 403
    assert client.post("/graphql", json={"query": "." * 32768}).status_code == 413
    assert client.get("/v1/audit?limit=101").status_code == 422
    assert client.post("/v1/ask", json={"question": "Open jobs?"}).status_code == 404
    about = client.get("/v1/about", headers={"traceparent": TRACE})
    assert about.json()["synthetic"] and about.json()["site"] == "FGI"
    assert about.headers["traceparent"].split("-")[1] == TRACE.split("-")[1]
    assert about.headers["traceparent"] != TRACE
    assert "neo" not in about.json()["interfaces"]
    assert "/v1/truths/{truth_id}" in client.get("/openapi.json").json()["paths"]


def test_semantic_engine_and_graphql(client):
    truth = client.get("/v1/truths/work.open_jobs").json()
    assert truth["status"] == "published_demo" and truth["version"] == "1.0.0"
    assert not {"measure", "predicate"} & truth.keys()
    assert client.get("/v1/truths/unknown").status_code == 404
    q = {"metric": "work.open_jobs", "grain": "aircraft", "limit": 1}
    result = client.post("/v1/semantic/query", json=q).json()
    assert result["synthetic"] and result["truncated"] and len(result["rows"]) == 1
    for change, code in [
        ({"limit": 501}, 422),
        ({"sql": "SELECT 1"}, 422),
        ({"filters": {"team": True}}, 422),
        ({"filters": {"unknown": 1}}, 400),
        ({"metric": "labor.rework.open_only"}, 400),
        ({"version": "0.0.0"}, 409),
    ]:
        assert client.post("/v1/semantic/query", json=q | change).status_code == code
    response = client.post(
        "/graphql",
        json={
            "query": """query Lookup($id: ID!) {
            truth(id:$id) { id version status definition evidence }
            semantic(metric:"work.open_jobs", limit:1) { synthetic rows { member value } }
        }""",
            "variables": {"id": q["metric"]},
            "operationName": "Lookup",
        },
    ).json()["data"]
    assert response["truth"]["definition"] == truth["definition"]
    assert response["semantic"]["rows"] == result["rows"]


@pytest.mark.parametrize(
    "query",
    [
        'mutation { publish(id:"x") }',
        "{ __schema { queryType { name } } }",
        '{ truth(id:"work.open_jobs") { measure } }',
        '{ truth(id:"work.open_jobs") { id } also: truth(id:"work.open_jobs") { id } }',
        '{ semantic(metric:"work.open_jobs", limit:101) { rows { value } } }',
        '{ semantic(metric:"labor.rework.open_only") { rows { value } } }',
        '{ truth(id:"work.open_jobs") { ...T } } fragment T on Truth { id }',
        '{ truth(id:"work.open_jobs") { ' + "id " * 32 + "} }",
    ],
)
def test_graphql_rejects_unsafe_and_excessive_queries(client, query):
    reply = client.post("/graphql", json={"query": query})
    assert reply.status_code == 400 and "errors" in reply.json()


def draft(client, auth, **changes):
    reply = client.post("/v1/drafts", headers=auth["draft"], json=DRAFT | changes)
    assert reply.status_code == 201 and reply.json()["status"] == "draft"
    return "/v1/drafts/" + reply.json()["id"], {"digest": reply.json()["digest"]}


def test_publication_separates_roles_versions_and_executable_contracts(client, auth):
    assert client.get("/v1/knowledge").json()["definitions"] == []
    assert (
        client.post("/v1/drafts", headers=auth["draft"], json=DRAFT | {"sql": "SELECT 1"}).status_code
        == 422
    )
    path, digest = draft(client, auth)
    assert client.post("/v1/drafts", headers=auth["draft"], json=DRAFT).status_code == 409
    assert client.post(path + "/publish", headers=auth["publish"], json=digest).status_code == 409
    approval = digest | {"decision": "approve"}
    for role in ("draft", "read", "publish"):
        assert client.post(path + "/review", headers=auth[role], json=approval).status_code == 403
    assert (
        client.post(
            path + "/review", headers=auth["review"], json=approval | {"digest": "0" * 64}
        ).status_code
        == 409
    )
    assert (
        client.post(path + "/review", headers=auth["review"], json=approval).json()["status"] == "approved"
    )
    assert client.get("/v1/events").json()["data"] == []
    assert client.get("/v1/knowledge").json()["definitions"] == []
    assert client.post(path + "/publish", headers=auth["review"], json=digest).status_code == 403
    response = client.post(path + "/publish", headers=auth["publish"] | {"traceparent": TRACE}, json=digest)
    assert response.json()["status"] == "published"
    assert client.post(path + "/publish", headers=auth["publish"], json=digest).status_code == 409
    # New process, same SQLite registry.
    with TestClient(create_app(), client=LOCAL, headers=auth["read"]) as restarted:
        assert restarted.get("/v1/knowledge").json() == {
            "format": "focus.knowledge.v1",
            "site": "FGI",
            "definitions": [
                {
                    "id": DRAFT["truth_id"],
                    "version": "1.0.0",
                    "status": "published",
                    "roles": ["admin"],
                    "title": DRAFT["title"],
                    "text": DRAFT["definition"],
                    "aliases": [],
                    "entities": [],
                }
            ],
        }
        assert restarted.get(path).json()["status"] == "published"
        assert restarted.get("/v1/truths/work.open_jobs").json()["status"] == "published_demo"
        page = restarted.get("/v1/events").json()
        assert page["meta"] == {"next": 1, "more": False}
        (event,) = page["data"]
        assert event["specversion"] == "1.0" and event["type"] == "blackbox.knowledge.published.v1"
        assert event["traceparent"] == response.headers["traceparent"]
        assert event["data"]["digest"] == digest["digest"]
        assert DRAFT["definition"] not in json.dumps(event)
        assert restarted.get("/v1/events?after=1").json()["data"] == []
        audit = restarted.get("/v1/audit?limit=2").json()
        assert [x["role"] for x in audit["data"]] == ["draft", "review"]
        assert audit["meta"] == {"next": 2, "more": True}
        assert restarted.get("/v1/audit?after=2").json()["data"][0]["role"] == "publish"


def test_rejection_and_stale_draft_cannot_publish(client, auth):
    path, digest = draft(client, auth)
    assert (
        client.post(path + "/review", headers=auth["review"], json=digest | {"decision": "reject"}).json()[
            "status"
        ]
        == "rejected"
    )
    assert client.post(path + "/publish", headers=auth["publish"], json=digest).status_code == 409
    pending = [draft(client, auth, version=v) for v in ("v2", "v3")]
    for path, digest in pending:
        assert client.post(
            path + "/review", headers=auth["review"], json=digest | {"decision": "approve"}
        ).is_success
    for (path, digest), expected in zip(pending, [200, 409]):
        assert client.post(path + "/publish", headers=auth["publish"], json=digest).status_code == expected
    path, digest = draft(client, auth, version="v4")
    assert client.post(
        path + "/review", headers=auth["review"], json=digest | {"decision": "approve"}
    ).is_success
    assert client.post(path + "/publish", headers=auth["publish"], json=digest).is_success
    assert [d["version"] for d in client.get("/v1/knowledge").json()["definitions"]] == ["v4"]
    assert len(client.get("/v1/events").json()["data"]) == 2


def test_event_failure_rolls_back_publication(client, auth, tmp_path):
    path, digest = draft(client, auth)
    assert client.post(
        path + "/review", headers=auth["review"], json=digest | {"decision": "approve"}
    ).is_success
    with sqlite3.connect(tmp_path / "registry.sqlite") as db:
        db.execute("CREATE TRIGGER fail BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT,'test'); END")
    assert client.post(path + "/publish", headers=auth["publish"], json=digest).status_code == 503
    assert client.get(path).json()["status"] == "approved"
    assert client.get("/v1/knowledge").json()["definitions"] == []
    assert client.get("/v1/events").json()["data"] == []


def test_neo_read_through_uses_local_origin_and_scoped_credential(auth, monkeypatch):
    token = secrets.token_urlsafe(32)
    monkeypatch.setenv("NEO_URL", "http://127.0.0.1:9002")
    monkeypatch.setenv("NEO_TOKEN", token)
    calls = []

    def fake_request(self, request):
        calls.append(request)
        if len(calls) > 1:
            return httpx.Response(302, headers={"Location": "https://example.invalid"})
        return httpx.Response(200, json={"answer": "Synthetic jobs", "citations": [], "internal": "omit"})

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", fake_request)
    with TestClient(create_app(), client=LOCAL, headers=auth["read"]) as client:
        body = {"question": "Open jobs?"}
        response = client.post("/v1/ask", headers={"traceparent": TRACE}, json=body)
        assert response.json() == {"answer": "Synthetic jobs", "citations": []}
        (request,) = calls
        assert str(request.url) == "http://127.0.0.1:9002/v1/ask"
        assert request.headers["authorization"] == f"Bearer {token}"
        assert request.headers["traceparent"] == response.headers["traceparent"]
        assert json.loads(request.content) == body
        assert client.post("/v1/ask", json=body).status_code == 502
        assert len(calls) == 2


def test_modified_definition_cannot_use_old_approval(client, auth, tmp_path):
    path, digest = draft(client, auth)
    assert client.post(
        path + "/review", headers=auth["review"], json=digest | {"decision": "approve"}
    ).is_success
    with sqlite3.connect(tmp_path / "registry.sqlite") as db:
        db.execute("UPDATE drafts SET body=replace(body,'full fleet','one team')")
    assert client.post(path + "/publish", headers=auth["publish"], json=digest).status_code == 503
    assert client.get("/v1/knowledge").json()["definitions"] == []
    assert client.get("/v1/events").json()["data"] == []


def test_autoseed_is_separate_from_registry(auth, monkeypatch, tmp_path):
    location = tmp_path / "fresh" / "demo.sqlite"
    monkeypatch.setenv("BLACKBOX_DB", str(location))
    with TestClient(create_app(), client=LOCAL, headers=auth["read"]) as client:
        assert client.get("/v1/about").json()["snapshot"].startswith("synthetic-v2-seed42-")
    assert location.is_file()
    monkeypatch.setenv("BLACKBOX_REGISTRY", str(location))
    with pytest.raises(RuntimeError, match="separate"), TestClient(create_app(), client=LOCAL):
        pass
