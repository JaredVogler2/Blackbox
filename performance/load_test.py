"""Closed-loop HTTP concurrency benchmark against a LOCAL synthetic service only."""
import argparse
import json
import math
import time
import platform
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse
import httpx
from .benchmarks import stats,BUDGETS,git_commit

OPS={
"http_semantic":("/v1/semantic/query",{"metric":"labor.rework.actual_hours","grain":"aircraft","limit":100}),
"http_neo":("/v1/studio/ask",{"question":"Show rework hours by aircraft","provider":"deterministic"})}
def run(base,levels,requests,out):
    parsed=urlparse(base)
    if parsed.scheme!="http" or parsed.hostname not in ("127.0.0.1","localhost","::1") or parsed.username or parsed.password:raise ValueError("Load test is loopback-only; use separately approved staging tests")
    with httpx.Client(base_url=base,timeout=15,trust_env=False) as c:
        h=c.get("/v1/health");h.raise_for_status()
        fixture=h.json()
        if fixture.get("enterprise_connected") is not False:raise RuntimeError("Not a verified synthetic deployment")
        expected=c.post(*[OPS["http_semantic"][0]],json=OPS["http_semantic"][1]);expected.raise_for_status();expected=expected.json()
        assert expected["synthetic"] and not expected["truncated"]
    reports=[];failures=[]
    for level in levels:
        if not 1<=level<=50:raise ValueError("Concurrency must be 1..50")
        for case,(path,payload) in OPS.items():
            n=max(requests,level,BUDGETS["reference"]["min_samples"])
            def one(i):
                start=time.perf_counter()
                try:
                    r=client.post(path,json=payload)
                    r.raise_for_status();data=r.json()
                    result=data if case=="http_semantic" else data["result"]
                    if result!=expected:raise ValueError("result mismatch")
                    return (time.perf_counter()-start)*1000,None
                except Exception as e:
                    return (time.perf_counter()-start)*1000,type(e).__name__
            with httpx.Client(base_url=base,timeout=15,trust_env=False,limits=httpx.Limits(max_connections=level,max_keepalive_connections=level)) as client:
                start=time.perf_counter()
                with ThreadPoolExecutor(max_workers=level) as pool:records=list(pool.map(one,range(n)))
                elapsed=time.perf_counter()-start
            failures_count=sum(e is not None for _,e in records)
            summary={**stats([t for t,e in records]),"case":case,"concurrency":level,"errors":failures_count,"error_rate":failures_count/n,"requests_per_sec":round(n/elapsed,2),"p95_target_ms":BUDGETS["reference"]["p95_ms"][case]}
            if failures_count or summary["p95_ms"]>summary["p95_target_ms"]:failures.append({"case":case,"concurrency":level})
            reports.append(summary)
    report={"mode":"local loopback HTTP, warmed fixed synthetic fixture; no LLM/provider","commit":git_commit(),"fixture":fixture,"platform":platform.platform(),"cases":reports,"failures":failures}
    p=Path(out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    return not failures
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--base",default="http://127.0.0.1:8000");p.add_argument("--concurrency",default="1,10,25,50");p.add_argument("--requests",type=int,default=100);p.add_argument("--out",default="build_state/performance/http.json");a=p.parse_args()
    raise SystemExit(0 if run(a.base,[int(i) for i in a.concurrency.split(",")],a.requests,a.out) else 1)
