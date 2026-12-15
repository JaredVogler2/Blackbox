"""One allowlisted semantic engine for REST, MCP and local consumers."""
import json
from contextlib import closing
from pathlib import Path
from collections import deque
from .db import connect, db_path
from functools import lru_cache
from .performance import RESULT_CACHE, GRAPH_CACHE, SCOPE, signature, fingerprint, read_session, QueryBudgetExceeded

CONTRACTS={r["id"]:r for r in json.loads(Path(__file__).with_name("contracts.json").read_text())}
CONTRACT_FINGERPRINT=fingerprint(CONTRACTS)
GRAINS={"cert":"j.cert","supplier":"o.supplier","severity":"q.severity","area":"w.area","tool":"r.tool","job":"j.id","aircraft":"j.aircraft_id","team":"j.team","position":"j.position","program":"a.program"}
FILTERS={"cert":"j.cert","supplier":"o.supplier","severity":"q.severity","work_type":"w.work_type","aircraft":"j.aircraft_id","team":"j.team","position":"j.position","status":"j.status","charge":"l.charge"}
SOURCES={"labor":"labor l JOIN job j ON j.id=l.job_id JOIN aircraft a ON a.id=j.aircraft_id","job":"job j JOIN aircraft a ON a.id=j.aircraft_id","part":"part p JOIN job j ON j.id=p.job_id JOIN aircraft a ON a.id=j.aircraft_id"}

SOURCES.update({
    "schedule":"schedule s JOIN job j ON j.id=s.job_id JOIN aircraft a ON a.id=j.aircraft_id",
    "quality":"quality q JOIN job j ON j.id=q.job_id JOIN aircraft a ON a.id=j.aircraft_id",
    "order_detail":"order_detail o JOIN part p ON p.id=o.part_id JOIN job j ON j.id=p.job_id JOIN aircraft a ON a.id=j.aircraft_id",
    "work_order":"work_order w JOIN job j ON j.id=w.job_id JOIN aircraft a ON a.id=j.aircraft_id",
    "resource_requirement":"resource_requirement r JOIN job j ON j.id=r.job_id JOIN aircraft a ON a.id=j.aircraft_id",
})

def catalog():
    # Never return executable query fragments in the public-facing catalog.
    return [{k:v for k,v in t.items() if k not in ("measure","predicate")} for t in CONTRACTS.values()]

def truth(truth_id):
    t=CONTRACTS.get(truth_id)
    if t is None:raise ValueError("unknown truth")
    return {k:v for k,v in t.items() if k not in ("measure","predicate")}

@lru_cache(maxsize=512)
def compiled_query(metric,grain,filter_names):
    t=CONTRACTS[metric]
    where=[t["predicate"]]+[FILTERS[k]+" = ?" for k in filter_names]
    g=GRAINS[grain]
    return f"SELECT {g} AS member, {t['measure']} AS value FROM {SOURCES[t['source']]} WHERE {' AND '.join(where)} GROUP BY {g} ORDER BY {g} LIMIT ?"

def semantic(metric, grain="aircraft", filters=None, limit=1000, path=None, *, use_cache=True, use_materialized=True):
    t=CONTRACTS.get(metric)
    if not t or t["status"]!="published_demo":
        raise ValueError("unknown or unpublished metric")
    if grain not in t["grains"]:
        raise ValueError("unsupported grain")
    if not isinstance(limit,int) or not 1<=limit<=5000:
        raise ValueError("limit must be 1..5000")
    filters=filters or {}
    if not isinstance(filters,dict) or any(k not in t["filters"] for k in filters):
        raise ValueError("unsupported filter")
    if any(not isinstance(v,(str,int)) or isinstance(v,bool) for v in filters.values()):
        raise ValueError("filter values must be strings or integers")
    path=Path(path or db_path()).resolve()
    snap=signature(path)
    filter_names=tuple(sorted(filters))
    args=[filters[k] for k in filter_names]+[limit+1]
    sql=compiled_query(metric,grain,filter_names)
    key=(SCOPE,CONTRACT_FINGERPRINT,t["version"],snap,metric,grain,tuple((k,type(filters[k]).__name__,filters[k]) for k in filter_names),limit)
    def compute():
        if use_materialized and not filters:
            from .materialized import lookup
            material=lookup(path,snap,CONTRACT_FINGERPRINT,metric,grain)
            if material is not None:
                return {**material,"truncated":len(material["rows"])>limit,"rows":material["rows"][:limit]}
        with read_session(path) as c:
            rows=[dict(r) for r in c.execute(sql,args)]
            # Fixture metadata identifies the seed. Runtime signature also invalidates cached reads.
            snapshot=c.execute("SELECT snapshot FROM fixture_info").fetchone()[0]
        return {"metric":metric,"version":t["version"],"grain":grain,"filters":filters,"unit":t["unit"],"synthetic":True,"snapshot":snapshot,"truncated":len(rows)>limit,"rows":rows[:limit]}
    if not use_cache:return compute()
    return RESULT_CACHE.run(key,compute,lambda:signature(path)==snap)


def aircraft(path=None):
    with read_session(path) as c:
        return [dict(r) for r in c.execute("SELECT id,program FROM aircraft ORDER BY id")]

def certification(path=None):
    # Aggregate each many-side separately before joining.
    with read_session(path) as c:
        return [dict(r) for r in c.execute("""
        WITH demand AS (SELECT cert,COUNT(*) AS open_jobs FROM job WHERE status='open' GROUP BY cert),
        supply AS (SELECT cert,SUM(available) AS available_mechanics FROM mechanic GROUP BY cert)
        SELECT d.cert,d.open_jobs,COALESCE(s.available_mechanics,0) AS available_mechanics
        FROM demand d LEFT JOIN supply s ON s.cert=d.cert ORDER BY d.open_jobs DESC,d.cert
        """)]

def impact(job_id, max_nodes=1000, path=None, *, use_cache=True):
    if not isinstance(max_nodes,int) or not 1<=max_nodes<=5000:
        raise ValueError("max_nodes must be 1..5000")
    path=Path(path or db_path()).resolve()
    snap=signature(path)
    key=(SCOPE,snap,"graph-v2",job_id,max_nodes)
    def compute():
        with read_session(path) as c:
            if not c.execute("SELECT 1 FROM job WHERE id=?",(job_id,)).fetchone():
                raise ValueError("unknown job")
            seen={job_id};frontier=[job_id];edges=[];truncated=False
            while frontier:
                next_frontier=[]
                # Bound the IN list and batch indexed outgoing-edge reads.
                for offset in range(0,len(frontier),200):
                    batch=frontier[offset:offset+200]
                    grouped={n:[] for n in batch}
                    sql="SELECT predecessor,successor FROM dependency WHERE predecessor IN ("+",".join("?" for _ in batch)+") ORDER BY predecessor,successor"
                    for r in c.execute(sql,batch):grouped[r[0]].append(r[1])
                    for n in batch:
                        for s in grouped[n]:
                            if s not in seen:
                                if len(seen)>=max_nodes:
                                    truncated=True;continue
                                seen.add(s);next_frontier.append(s)
                            edges.append({"from":n,"to":s})
                            if len(edges)>=20000:
                                return {"root":job_id,"nodes":sorted(seen),"edges":edges,"truncated":True,"synthetic":True}
                frontier=next_frontier
        return {"root":job_id,"nodes":sorted(seen),"edges":edges,"truncated":truncated,"synthetic":True}
    return GRAPH_CACHE.run(key,compute,lambda:signature(path)==snap) if use_cache else compute()


def review(truth_id, decision, note, expected_revision=0, path=None):
    if truth(truth_id)["status"]!="candidate":
        raise ValueError("only candidate truths can be reviewed")
    if decision not in {"approve_candidate","revise","split","reject"} or not note.strip() or len(note)>4000:
        raise ValueError("valid decision and evidence note required")
    with closing(connect(path)) as c, c:
        c.execute("BEGIN IMMEDIATE")
        row=c.execute("SELECT revision FROM review WHERE truth_id=?",(truth_id,)).fetchone()
        revision=row[0] if row else 0
        if revision!=expected_revision:
            raise ValueError("stale revision; reload review queue")
        revision+=1
        c.execute("INSERT INTO review VALUES(?,?,?,?) ON CONFLICT(truth_id) DO UPDATE SET revision=excluded.revision,decision=excluded.decision,note=excluded.note",(truth_id,revision,decision,note))
        c.execute("INSERT INTO review_event(truth_id,revision,decision,note) VALUES(?,?,?,?)",(truth_id,revision,decision,note))
    return {"truth_id":truth_id,"revision":revision,"decision":decision,"note":note,"published":False}

def review_queue(path=None):
    with closing(connect(path)) as c:
        saved={r["truth_id"]:dict(r) for r in c.execute("SELECT * FROM review")}
    return [{**t,"review":saved.get(t["id"],{"revision":0,"decision":"pending","note":""})} for t in catalog() if t["status"]=="candidate"]
