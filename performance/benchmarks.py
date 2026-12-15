"""Measure actual synthetic service computation; no live providers or network."""
import argparse
import json
import math
import os
import platform
import resource
import subprocess
import tempfile
import time
from pathlib import Path
from reference_implementation import engine,studio,materialized
from reference_implementation.db import seed
from reference_implementation.performance import RESULT_CACHE,INTENT_CACHE,GRAPH_CACHE,read_session,info

BUDGETS=json.loads(Path(__file__).with_name("budgets.json").read_text())
def percentile(samples,p):
    return sorted(samples)[max(0,math.ceil(len(samples)*p/100)-1)]
def stats(samples):
    return {"n":len(samples),"p50_ms":round(percentile(samples,50),3),"p95_ms":round(percentile(samples,95),3),"p99_ms":round(percentile(samples,99),3),"max_ms":round(max(samples),3)}
def timed(fn,n):
    times=[]
    for _ in range(n):
        a=time.perf_counter();fn();times.append((time.perf_counter()-a)*1000)
    return stats(times)
def git_commit():
    try:return subprocess.check_output(["git","rev-parse","HEAD"],text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError):return "unknown"
def run(aircraft,jobs,samples,output):
    if samples<BUDGETS["reference"]["min_samples"]:raise ValueError("At least 30 samples required")
    with tempfile.TemporaryDirectory(prefix="blackbox-bench-") as tmp:
        p=Path(tmp)/"bench.sqlite"
        a=time.perf_counter();seed(p,aircraft,jobs);seed_ms=(time.perf_counter()-a)*1000
        os.environ["BLACKBOX_DB"]=str(p)
        RESULT_CACHE.clear();INTENT_CACHE.clear();GRAPH_CACHE.clear()
        args={"metric":"labor.rework.actual_hours","grain":"aircraft","limit":100}
        expected=engine.semantic(**args,use_cache=False,use_materialized=False)
        with read_session(p) as c:
            direct=[dict(r) for r in c.execute("SELECT j.aircraft_id member,SUM(l.hours) value FROM labor l JOIN job j ON j.id=l.job_id WHERE charge='REWORK' GROUP BY j.aircraft_id ORDER BY j.aircraft_id")]
            assert direct==expected["rows"]
            graph_edges=c.execute("SELECT COUNT(*) FROM dependency").fetchone()[0]
            plan=[r[3] for r in c.execute("EXPLAIN QUERY PLAN "+engine.compiled_query(args["metric"],args["grain"],()),(101,))]
        def check(r):
            if r!=expected:raise AssertionError("Benchmark result differs from authoritative synthetic calculation")
        question="Show rework hours by aircraft"
        cases={}
        cases["truth_definition"]=timed(lambda:engine.truth(args["metric"]),samples)
        studio.route(question)
        cases["intent_warm"]=timed(lambda:studio.route(question),samples)
        cases["semantic_uncached"]=timed(lambda:check(engine.semantic(**args,use_cache=False,use_materialized=False)),samples)
        check(engine.semantic(**args))
        cases["semantic_cached"]=timed(lambda:check(engine.semantic(**args)),samples)
        a=time.perf_counter();materialized.build(p);materialize_ms=(time.perf_counter()-a)*1000
        cases["semantic_materialized"]=timed(lambda:check(engine.semantic(**args,use_cache=False)),samples)
        cases["graph_uncached"]=timed(lambda:engine.impact("SIM-001-J00000",min(500,jobs),use_cache=False),samples)
        cases["cross_domain"]=timed(studio.exposure,samples)
        cases["neo_deterministic"]=timed(lambda:studio.execute_plan(studio.route(question)),samples)
        targets=BUDGETS["reference"]["p95_ms"]
        failures=[k for k,v in cases.items() if v["p95_ms"]>targets[k]]
        report={"mode":"synthetic core; not HTTP or provider latency","commit":git_commit(),"aircraft":aircraft,"jobs":aircraft*jobs,"graph_edges":graph_edges,"seed_ms":round(seed_ms,3),"materialize_ms":round(materialize_ms,3),"peak_rss_platform_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"platform":platform.platform(),"python":platform.python_version(),"cpu_count":os.cpu_count(),"query_plan":plan,"cases":cases,"p95_targets_ms":{k:targets[k] for k in cases},"failures":failures,"cache":info()}
    out=Path(output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2));return not failures
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--aircraft",type=int,default=12);p.add_argument("--jobs",type=int,default=500,help="jobs per aircraft");p.add_argument("--samples",type=int,default=30);p.add_argument("--out",default="build_state/performance/core.json")
    a=p.parse_args();raise SystemExit(0 if run(a.aircraft,a.jobs,a.samples,a.out) else 1)
