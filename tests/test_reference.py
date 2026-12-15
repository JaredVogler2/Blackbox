import sqlite3
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from reference_implementation.db import seed
from reference_implementation import engine
from reference_implementation.api import app

@pytest.fixture
def db(tmp_path,monkeypatch):
    p=seed(tmp_path/"test.sqlite",2,12)
    monkeypatch.setenv("BLACKBOX_DB",str(p))
    return p

def test_rework_reconciles(db):
    result=engine.semantic("labor.rework.actual_hours","aircraft")
    with sqlite3.connect(db) as c:
        expected=dict(c.execute("SELECT j.aircraft_id,SUM(l.hours) FROM job j JOIN labor l ON l.job_id=j.id WHERE l.charge='REWORK' GROUP BY j.aircraft_id"))
    assert {r["member"]:r["value"] for r in result["rows"]}==expected

def test_grain_conservation(db):
    for metric in ["labor.actual_hours","labor.planned_hours","labor.rework.actual_hours","material.late_parts"]:
        a=engine.semantic(metric,"aircraft")["rows"]
        j=engine.semantic(metric,"job")["rows"]
        assert sum(r["value"] for r in a)==sum(r["value"] for r in j)

def test_invalid_parameters_and_candidate(db):
    for metric,grain,filters in [("labor.actual_hours","drop",{}),("labor.planned_hours","aircraft",{"charge":"BASE"}),("labor.rework.open_only","aircraft",{})]:
        with pytest.raises(ValueError): engine.semantic(metric,grain,filters)
    assert engine.semantic("labor.actual_hours","aircraft",{"aircraft":"' OR 1=1 --"})["rows"]==[]

def test_filter_and_limit(db):
    assert engine.semantic("labor.actual_hours","aircraft",{"aircraft":"SIM-001"})["rows"][0]["member"]=="SIM-001"
    assert engine.semantic("labor.actual_hours","job",limit=1)["truncated"]

def test_graph_bounded(db):
    root="SIM-001-J00000"
    result=engine.impact(root,4)
    assert len(result["nodes"])==4 and result["truncated"]
    assert all(e["from"] in result["nodes"] and e["to"] in result["nodes"] for e in result["edges"])

def test_review_never_publishes(db):
    tid="labor.rework.open_only"
    assert engine.review(tid,"approve_candidate","fixture evidence")["published"] is False
    assert engine.review_queue()[0]["review"]["revision"]==1
    with pytest.raises(ValueError): engine.review(tid,"reject","stale",0)
    with pytest.raises(ValueError): engine.semantic(tid)

def test_api(db):
    c=TestClient(app)
    assert c.get("/").status_code==200
    assert c.get("/v1/truths").status_code==200
    assert c.post("/v1/semantic/query",json={"metric":"labor.actual_hours"}).json()==engine.semantic("labor.actual_hours")
    assert c.post("/v1/semantic/query",json={"metric":"unknown"}).status_code==400
    assert "/v1/semantic/query" in c.get("/openapi.json").json()["paths"]

def test_discovery():
    from reference_implementation.discover import inventory
    root=Path(__file__).resolve().parents[1]/"reference_implementation"/"example_sql"
    records=inventory(root)
    assert len(records)==6 and all(r["status"]=="discovered" for r in records)
    assert any("labor" in " ".join(s["tables"]) for r in records for s in r["statements"])

def test_no_overwrite(db):
    with pytest.raises(FileExistsError): seed(db,1,2)
