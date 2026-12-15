def test_hosted_sandbox(monkeypatch):
    from fastapi.testclient import TestClient
    import app as hosted
    monkeypatch.setenv("BLACKBOX_DB", str(hosted._demo_db))
    with TestClient(hosted.app) as client:
        assert "HOSTED DEMO" in client.get("/").text
        assert client.get("/v1/health").json()["jobs"] == 1000
        assert len(client.get("/v1/aircraft").json()) == 10
        response = client.post("/v1/semantic/query", json={"metric":"labor.rework.actual_hours","grain":"aircraft","filters":{"aircraft":"SIM-001"}})
        assert response.status_code == 200
        assert response.json()["rows"][0]["member"] == "SIM-001"
        assert client.post("/v1/review/labor.rework.open_only", json={"decision":"reject","note":"demo"}).status_code == 404
        assert "/v1/review/{truth_id}" not in client.get("/openapi.json").json()["paths"]
        assert client.post("/v1/graph/impact", json={"job_id":"SIM-001-J00000","max_nodes":10}).json()["truncated"]
