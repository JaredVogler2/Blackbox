"""One allowlisted semantic engine for REST, MCP and local consumers."""
import json
from contextlib import closing
from pathlib import Path
from collections import deque
from .db import connect

CONTRACTS={r["id"]:r for r in json.loads(Path(__file__).with_name("contracts.json").read_text())}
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
    for t in catalog():
        if t["id"]==truth_id:
            return t
    raise ValueError("unknown truth")

def semantic(metric, grain="aircraft", filters=None, limit=1000, path=None):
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
    where=[t["predicate"]]
    params=[]
    for k,v in sorted(filters.items()):
        where.append(FILTERS[k]+" = ?")
        params.append(v)
    g=GRAINS[grain]
    sql=f"SELECT {g} AS member, {t['measure']} AS value FROM {SOURCES[t['source']]} WHERE {' AND '.join(where)} GROUP BY {g} ORDER BY {g} LIMIT ?"
    with closing(connect(path)) as c:
        c.execute("PRAGMA query_only=ON")
        rows=[dict(r) for r in c.execute(sql,params+[limit+1])]
    return {"metric":metric,"version":t["version"],"grain":grain,"filters":filters,"unit":t["unit"],"synthetic":True,"truncated":len(rows)>limit,"rows":rows[:limit]}

def aircraft(path=None):
    with closing(connect(path)) as c:
        return [dict(r) for r in c.execute("SELECT id,program FROM aircraft ORDER BY id")]

def certification(path=None):
    # Aggregate each many-side separately before joining.
    with closing(connect(path)) as c:
        return [dict(r) for r in c.execute("""
        WITH demand AS (SELECT cert,COUNT(*) AS open_jobs FROM job WHERE status='open' GROUP BY cert),
        supply AS (SELECT cert,SUM(available) AS available_mechanics FROM mechanic GROUP BY cert)
        SELECT d.cert,d.open_jobs,COALESCE(s.available_mechanics,0) AS available_mechanics
        FROM demand d LEFT JOIN supply s ON s.cert=d.cert ORDER BY d.open_jobs DESC,d.cert
        """)]

def impact(job_id, max_nodes=1000, path=None):
    if not isinstance(max_nodes,int) or not 1<=max_nodes<=5000:
        raise ValueError("max_nodes must be 1..5000")
    with closing(connect(path)) as c:
        if not c.execute("SELECT 1 FROM job WHERE id=?",(job_id,)).fetchone():
            raise ValueError("unknown job")
        seen={job_id}; queue=deque([job_id]); edges=[]; truncated=False
        while queue:
            n=queue.popleft()
            for r in c.execute("SELECT successor FROM dependency WHERE predecessor=? ORDER BY successor",(n,)):
                s=r[0]
                if s not in seen:
                    if len(seen)>=max_nodes:
                        truncated=True
                        continue
                    seen.add(s); queue.append(s)
                edges.append({"from":n,"to":s})
    return {"root":job_id,"nodes":sorted(seen),"edges":edges,"truncated":truncated,"synthetic":True}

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
