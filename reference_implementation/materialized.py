"""Optional exact precomputed aggregates for a fixed synthetic snapshot.

Build explicitly, never on a user request. No source writes. Atomically replace a
sidecar tied to source file signature and full contract hash. No filtering,
reaggregation or approximation. Stale/invalid sidecars fall back to live SQL.
"""
import argparse
import json
import os
import tempfile
from functools import lru_cache
from pathlib import Path
from .performance import signature

COMMON=("labor.actual_hours","labor.rework.actual_hours","labor.planned_hours","work.open_jobs","material.late_parts","schedule.overdue_jobs","quality.open_events")
GRAINS=("aircraft","team","position","program")

def sidecar(path):return Path(str(Path(path).resolve())+".aggregates.json")
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"))

@lru_cache(maxsize=4)
def load(path,stat):
    try:
        if Path(path).stat().st_size>8*1024*1024:return None
        return json.loads(Path(path).read_text())
    except (OSError,ValueError):return None

def lookup(path,source_sig,contract_hash,metric,grain):
    p=sidecar(path)
    try:s=p.stat();data=load(str(p),(s.st_ino,s.st_mtime_ns,s.st_size))
    except OSError:return None
    if not isinstance(data,dict) or data.get("contract_hash")!=contract_hash or canonical(data.get("signature"))!=canonical(source_sig):return None
    return data.get("aggregates",{}).get(metric+"|"+grain)

def build(path):
    from .engine import semantic,CONTRACT_FINGERPRINT,CONTRACTS
    path=Path(path).resolve();sig=signature(path);results={}
    for metric in COMMON:
        for grain in GRAINS:
            if grain not in CONTRACTS[metric]["grains"]:continue
            r=semantic(metric,grain,limit=5000,path=path,use_cache=False,use_materialized=False)
            if r["truncated"]:raise RuntimeError("Refusing incomplete aggregate")
            results[metric+"|"+grain]=r
    if signature(path)!=sig:raise RuntimeError("Source changed during materialization; discard and retry")
    target=sidecar(path)
    with tempfile.NamedTemporaryFile(mode="w",dir=target.parent,delete=False,encoding="utf8") as tmp:
        name=tmp.name
        json.dump({"signature":sig,"contract_hash":CONTRACT_FINGERPRINT,"aggregates":results},tmp,separators=(",",":"))
    try:os.replace(name,target)
    finally:
        if os.path.exists(name):os.unlink(name)
    load.cache_clear()
    return {"aggregates":len(results),"path":str(target),"snapshot":next(iter(results.values()))["snapshot"]}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--db",required=True);a=p.parse_args()
    print(json.dumps(build(a.db),indent=2))
