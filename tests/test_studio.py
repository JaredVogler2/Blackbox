import pytest
from reference_implementation import studio,engine
from reference_implementation.db import seed
from fastapi.testclient import TestClient
from reference_implementation.api import app

@pytest.fixture
def demo(tmp_path,monkeypatch):
    path=seed(tmp_path/"studio.sqlite",3,40)
    monkeypatch.setenv("BLACKBOX_DB",str(path))
    return path

def test_full_contracts_and_domains(demo):
    data=studio.overview()
    assert data["counts"]["truths"]==28 and data["counts"]["jobs"]==120
    assert data["counts"]["tables"]==11 and data["counts"]["conflicts"]==3
    for t in engine.catalog():
        if t["status"]=="candidate":
            with pytest.raises(ValueError):engine.semantic(t["id"])
        else:
            for g in t["grains"]:
                r=engine.semantic(t["id"],g)
                assert r["version"]==t["version"]

def test_lineage_and_conflicts(demo):
    x=studio.lineage("labor.planned_hours")
    assert {n["kind"] for n in x["nodes"]}=={"source","query","truth","interface","consumer"}
    f=next(c for c in studio.conflicts() if c["id"]=="C-002")
    assert f["values"][1]==2*f["values"][0]
    assert len(studio.sql_catalog())==28

def test_neo_paraphrases_and_scoping(demo):
    a=studio.route("Show actual rework hours by aircraft")
    b=studio.route("rework labor per aircraft")
    assert a==b
    assert studio.execute_plan(a)["rows"]==studio.execute_plan(b)["rows"]
    q=studio.execute_plan(studio.route("Which aircraft have the most late parts and certification shortage exposure?"))
    assert q["trace"][-1]["tool"]=="constraint_exposure"
    assert studio.route("what is the weather")["kind"]=="unsupported"
    assert studio.route("rework hours by supplier")["kind"]=="unsupported"
    with pytest.raises(ValueError):studio.execute_plan({"kind":"metric","arguments":{"metric":"labor.rework.open_only"}})
    with pytest.raises(ValueError):studio.execute_plan({"kind":"metric","arguments":{"metric":"labor.actual_hours","path":"/tmp/other"}})

def test_blueprint_and_exposure(demo):
    b=studio.blueprint("Build a dashboard for rework hours by team")
    assert b["mcp"]["arguments"]["grain"]=="team"
    assert b["request"]==b["mcp"]["arguments"]
    for r in studio.exposure()["rows"]:
        assert r["dual_exposed_jobs"]<=min(r["late_part_jobs"],r["scarce_cert_jobs"])
        assert r["exposed_jobs"]<=r["open_jobs"]

def test_api_catalog_and_tool_parity(demo):
    c=TestClient(app)
    for path in ["overview","sources","sql","apis","tools","build"]:
        assert c.get("/v1/studio/"+path).status_code==200
    args={"metric":"quality.total_events","grain":"aircraft"}
    mcp=c.post("/v1/studio/tools/call",json={"name":"execute_truth","arguments":args}).json()
    rest=c.post("/v1/semantic/query",json={**args,"limit":50}).json()
    assert mcp==rest
    assert c.post("/v1/studio/ask",json={"question":"actual rework hours by aircraft"}).status_code==200
    assert c.post("/v1/studio/tools/call",json={"name":"execute_truth","arguments":{"metric":"labor.actual_hours","path":"/tmp/test"}}).status_code==400
