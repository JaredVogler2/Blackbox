"""Cross-domain and contract coverage tests."""
import pytest
from reference_implementation import studio,engine
from reference_implementation.db import seed
from fastapi.testclient import TestClient
from reference_implementation.api import app

@pytest.fixture
def demo(tmp_path,monkeypatch):
    p=seed(tmp_path/"studio.sqlite",3,40);monkeypatch.setenv("BLACKBOX_DB",str(p));return p
def test_full_contracts(demo):
    counts=studio.overview()["counts"]
    assert counts["truths"]==28 and counts["jobs"]==120 and counts["tables"]==11
    for t in engine.catalog():
        if t["status"]=="candidate":
            with pytest.raises(ValueError):engine.semantic(t["id"])
        else:
            for g in t["grains"]:assert engine.semantic(t["id"],g)["version"]==t["version"]
def test_lineage_conflicts(demo):
    x=studio.lineage("labor.planned_hours")
    assert {n["kind"] for n in x["nodes"]}=={"source","query","truth","interface","consumer"}
    f=next(c for c in studio.conflicts() if c["id"]=="C-002")
    assert f["values"][1]==2*f["values"][0]
    assert len(studio.sql_catalog())==28
def test_neo_and_blueprint(demo):
    a=studio.route("Show actual rework hours by aircraft")
    b=studio.route("rework labor per aircraft")
    assert a==b and studio.execute_plan(a)["rows"]==studio.execute_plan(b)["rows"]
    assert studio.route("what is the weather")["kind"]=="unsupported"
    assert studio.route("rework hours by supplier")["kind"]=="unsupported"
    assert studio.blueprint("Build a dashboard for rework hours by team")["request"]["grain"]=="team"
    with pytest.raises(ValueError):studio.execute_plan({"kind":"metric","arguments":{"metric":"labor.actual_hours","path":"/tmp/other"}})
def test_exposure(demo):
    for r in studio.exposure()["rows"]:
        assert r["dual_exposed_jobs"]<=min(r["late_part_jobs"],r["scarce_cert_jobs"])
        assert r["exposed_jobs"]<=r["open_jobs"]
