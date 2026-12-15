import os
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient
from reference_implementation import engine,studio,materialized
from reference_implementation.db import seed
from reference_implementation.performance import BoundedCache,RESULT_CACHE,INTENT_CACHE,read_session,QueryBudgetExceeded

@pytest.fixture
def db(tmp_path,monkeypatch):
    p=seed(tmp_path/"perf.sqlite",2,30);monkeypatch.setenv("BLACKBOX_DB",str(p))
    RESULT_CACHE.clear();INTENT_CACHE.clear()
    return p

def test_cache_equivalence_and_scope(db,tmp_path):
    args={"metric":"labor.actual_hours","grain":"aircraft","filters":{"aircraft":"SIM-001"}}
    a=engine.semantic(**args);a["rows"][0]["value"]=-99
    b=engine.semantic(**args)
    assert b==engine.semantic(**args,use_cache=False,use_materialized=False)
    assert RESULT_CACHE.info()["hits"]>=1
    p=seed(tmp_path/"second.sqlite",1,12)
    assert engine.semantic(**args,path=p)["snapshot"]!=b["snapshot"]
    assert engine.semantic(**args,path=p)==engine.semantic(**args,path=p,use_cache=False)

def test_signature_invalidation_and_materialization(db):
    args={"metric":"labor.planned_hours","grain":"aircraft","limit":100}
    before=engine.semantic(**args)
    assert materialized.build(db)["aggregates"]==28
    assert engine.semantic(**args,use_cache=False)==before
    with sqlite3.connect(db) as c:c.execute("UPDATE job SET planned=planned+100 WHERE id='SIM-001-J00000'")
    after=engine.semantic(**args)
    assert after["rows"][0]["value"]==before["rows"][0]["value"]+100
    assert after==engine.semantic(**args,use_cache=False,use_materialized=False)

def test_cache_bounds_ttl_and_singleflight():
    c=BoundedCache(max_entries=2,max_bytes=200,ttl=.05,max_item=100)
    n=[0]
    def compute():
        n[0]+=1;time.sleep(.01);return {"value":7}
    with ThreadPoolExecutor(max_workers=8) as pool:
        assert list(pool.map(lambda _:c.run("same",compute),range(8)))==[{"value":7}]*8
    assert n[0]==1
    c.run("b",lambda:{"x":1});c.run("c",lambda:{"x":2})
    assert c.info()["entries"]<=2 and c.info()["bytes"]<=200
    time.sleep(.06);c.run("same",compute);assert n[0]==2
    c.run("huge",lambda:"x"*1000);assert c.info()["bypassed"]>=1

def test_readonly_and_graph(db):
    with read_session() as c:
        with pytest.raises(sqlite3.OperationalError):c.execute("DELETE FROM job")
    root="SIM-001-J00000"
    a=engine.impact(root,10,use_cache=False);b=engine.impact(root,10)
    assert a==b and a["truncated"] and len(a["nodes"])==10
    assert all(e["from"] in a["nodes"] and e["to"] in a["nodes"] for e in a["edges"])

def test_intent_cache_batch_and_timing(db):
    from reference_implementation.api import app
    a=studio.route("Show rework hours by aircraft")
    assert a==studio.route("  SHOW   rework hours by aircraft  ")
    assert INTENT_CACHE.info()["hits"]>=1
    c=TestClient(app)
    items=[{"metric":"labor.actual_hours","grain":"aircraft"},{"metric":"work.open_jobs","grain":"team"},{"metric":"bad"}]
    r=c.post("/v1/studio/batch",json={"operations":items})
    assert r.status_code==200 and "Server-Timing" in r.headers
    assert r.json()["results"][0]["result"]==engine.semantic(**items[0],limit=100)
    assert r.json()["results"][1]["ok"] and not r.json()["results"][2]["ok"]
    assert c.post("/v1/studio/batch",json={"operations":items*3}).status_code==422
    assert c.get("/v1/studio/performance").json()["read_concurrency"]==8
    answer=c.post("/v1/studio/ask",json={"question":"Show rework hours by aircraft"}).json()
    assert "timing_ms" in answer and answer["result"]["snapshot"].startswith("synthetic-v2")
