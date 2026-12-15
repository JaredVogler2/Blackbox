"""Shared, synthetic knowledge services used by REST, MCP and agent consumers."""
import hashlib
import json
import re
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from . import engine
from .db import connect
from .performance import read_session, INTENT_CACHE, SCOPE, fingerprint
from .discover import inventory

ROOT=Path(__file__).parent
TABLES={
"aircraft":("Production","One aircraft","id"),"job":("MES","One job","id"),
"labor":("Labor","One labor event","id"),"part":("Materials","One part demand","id"),
"dependency":("Planning","One directed job edge","predecessor + successor"),
"mechanic":("Resources","One fictional mechanic","id"),
"schedule":("Planning","One schedule per job","job_id"),
"quality":("Quality","One quality event","id"),
"order_detail":("Procurement","One order detail per part demand","part_id"),
"work_order":("MES","One classification per job","job_id"),
"resource_requirement":("Resources","One requirement per job","job_id")}
RELATIONS=[
("job","aircraft","aircraft_id → id","many:1"),("labor","job","job_id → id","many:1"),
("part","job","job_id → id","many:1"),("dependency","job","predecessor/successor → id","many:1"),
("schedule","job","job_id → id","1:1"),("quality","job","job_id → id","many:1"),
("order_detail","part","part_id → id","1:1"),("work_order","job","job_id → id","1:1"),
("resource_requirement","job","job_id → id","1:1"),("job","mechanic","cert = cert (aggregate separately)","many:many; not a fact join")]
TOOLS=[
{"name":"search_truths","description":"Search semantic definitions, aliases and domains.","parameters":{"query":{"type":"string","default":""}}},
{"name":"get_truth_definition","description":"Fetch definition, supported grains, evidence and version.","parameters":{"truth_id":{"type":"string"}}},
{"name":"execute_truth","description":"Run an executable truth against the shared semantic engine.","parameters":{"metric":{"type":"string"},"grain":{"type":"string","default":"aircraft"},"filters":{"type":"object","default":{}},"limit":{"type":"integer","default":50}}},
{"name":"source_catalog","description":"Inspect synthetic source schema, row grain and relationships.","parameters":{}},
{"name":"get_lineage","description":"Trace one business truth through SQL, source tables and interfaces.","parameters":{"truth_id":{"type":"string"}}},
{"name":"downstream_impact","description":"Bounded job dependency traversal.","parameters":{"job_id":{"type":"string"},"max_nodes":{"type":"integer","default":50}}},
{"name":"certification_demand","description":"Open jobs and available mechanics by certificate; not time-phased.","parameters":{}},
{"name":"constraint_exposure","description":"Rank aircraft by distinct open jobs exposed to late parts and scarce certificates.","parameters":{}},
{"name":"find_existing_api","description":"Find matching reusable operations and paths.","parameters":{"query":{"type":"string","default":""}}},
{"name":"developer_blueprint","description":"Generate an integration blueprint from the approved synthetic truth catalog.","parameters":{"question":{"type":"string"}}},
{"name":"job_context","description":"Retrieve one job with schedule, parts, quality and resource facts.","parameters":{"job_id":{"type":"string"}}}]
OPS=[
{"id":"semantic.query","method":"POST","path":"/v1/semantic/query","summary":"Execute governed metric at a selected grain","tool":"execute_truth","example":{"metric":"labor.rework.actual_hours","grain":"aircraft","filters":{},"limit":50}},
{"id":"truth.search","method":"GET","path":"/v1/studio/truths","summary":"Find definitions and aliases","tool":"search_truths","example":{"query":"rework"}},
{"id":"truth.definition","method":"GET","path":"/v1/truths/{truth_id}","summary":"Retrieve versioned definition","tool":"get_truth_definition","example":{"truth_id":"labor.actual_hours"}},
{"id":"sources.catalog","method":"GET","path":"/v1/studio/sources","summary":"Schema and relationship catalog","tool":"source_catalog","example":{}},
{"id":"lineage.trace","method":"GET","path":"/v1/studio/lineage/{truth_id}","summary":"Trace evidence and consuming interfaces","tool":"get_lineage","example":{"truth_id":"labor.actual_hours"}},
{"id":"graph.impact","method":"POST","path":"/v1/graph/impact","summary":"Bounded dependency traversal","tool":"downstream_impact","example":{"job_id":"SIM-001-J00000","max_nodes":50}},
{"id":"resources.certification","method":"GET","path":"/v1/resources/certification","summary":"Counts by certificate","tool":"certification_demand","example":{}},
{"id":"constraints.exposure","method":"GET","path":"/v1/studio/exposure","summary":"Rank aircraft by synthetic constraint exposure","tool":"constraint_exposure","example":{}},
{"id":"jobs.context","method":"GET","path":"/v1/studio/jobs/{job_id}","summary":"One-job cross-domain drilldown","tool":"job_context","example":{"job_id":"SIM-001-J00000"}},
{"id":"developer.blueprint","method":"POST","path":"/v1/studio/blueprint","summary":"Reusable development integration plan","tool":"developer_blueprint","example":{"question":"Build a rework hours dashboard by aircraft"}},
{"id":"neo.ask","method":"POST","path":"/v1/studio/ask","summary":"Natural language routing and grounded answer","tool":None,"example":{"question":"Which aircraft have the most late parts?"}},
{"id":"sql.inventory","method":"GET","path":"/v1/studio/sql","summary":"Parsed SQL evidence and conflicts","tool":None,"example":{}},
{"id":"review.queue","method":"GET","path":"/v1/review","summary":"Read candidate review queue","tool":None,"example":{}},
{"id":"mcp.catalog","method":"GET","path":"/v1/studio/tools","summary":"Discover callable tools","tool":None,"example":{}},
{"id":"build.manifest","method":"GET","path":"/v1/studio/build","summary":"Kiro production phase definitions","tool":None,"example":{}}]

def search_truths(query=""):
    words=re.findall(r"[a-z0-9]+",query.lower())
    return [t for t in engine.catalog() if all(w in re.sub(r"[^a-z0-9]+"," ",(" ".join([t["id"],t["definition"],*t.get("aliases",[])])).lower()) for w in words)]

def sources():
    with read_session() as c:
        result=[]
        for table,(domain,grain,key) in TABLES.items():
            cols=[{"name":r["name"],"type":r["type"],"required":bool(r["notnull"] or r["pk"]),"primary_key":bool(r["pk"])} for r in c.execute("PRAGMA table_info("+table+")")]
            result.append({"id":table,"domain":domain,"grain":grain,"key":key,"rows":c.execute("SELECT COUNT(*) FROM "+table).fetchone()[0],"columns":cols,"source":"synthetic SQLite","status":"available"})
    return {"sources":result,"relationships":[dict(source=a,target=b,on=d,cardinality=e) for a,b,d,e in RELATIONS],"snapshot":"SIM-2026-01","synthetic":True}

@lru_cache(maxsize=1)
def sql_catalog():
    records=[]
    for folder in ["example_sql","studio_sql"]:
        for r in inventory(ROOT/folder):
            path=ROOT/folder/r["path"]
            raw=path.read_text(encoding="utf-8")
            statements=r.get("statements",[])
            fingerprint=hashlib.sha256("\n".join(x["normalized"] for x in statements).encode()).hexdigest()
            evidence=[t["id"] for t in engine.catalog() if r["path"] in t["evidence"]]
            records.append({**r,"folder":folder,"sql":raw,"fingerprint":fingerprint,"truths":evidence,"classification":"candidate evidence; not executed"})
    return records

def conflicts():
    # Fixed trusted demo comparisons, not execution of harvested SQL.
    with read_session() as c:
        scalar=lambda sql:c.execute(sql).fetchone()[0] or 0
        rework=scalar("SELECT SUM(hours) FROM labor WHERE charge='REWORK'")
        open_rework=scalar("SELECT SUM(l.hours) FROM labor l JOIN job j ON j.id=l.job_id WHERE l.charge='REWORK' AND j.status='open'")
        planned=scalar("SELECT SUM(planned) FROM job")
        fanout=scalar("SELECT SUM(j.planned) FROM job j JOIN labor l ON l.job_id=j.id")
        late=scalar("SELECT COUNT(*) FROM part WHERE eta_day>required_day")
        open_late=scalar("SELECT COUNT(*) FROM part p JOIN job j ON j.id=p.job_id WHERE p.eta_day>p.required_day AND j.status='open'")
    return [
        {"id":"C-001","severity":"scope","candidate":"labor.rework.open_only","baseline":"labor.rework.actual_hours","evidence":["labor_rework.sql","rework_open.sql"],"values":[rework,open_rework],"unit":"hours","explanation":"One definition excludes completed jobs. Different scopes are not interchangeable.","recommendation":"Retain distinct truth IDs; approve only after defining scope."},
        {"id":"C-002","severity":"high","candidate":"labor.planned_hours.fanout_candidate","baseline":"labor.planned_hours","evidence":["planned.sql","fanout_bad.sql"],"values":[planned,fanout],"unit":"hours","explanation":"Joining a job-grain measure to two labor events duplicates planned hours.","recommendation":"Aggregate at job grain; reject fanout variant."},
        {"id":"C-003","severity":"scope","candidate":"material.late_parts.open_only_candidate","baseline":"material.late_parts","evidence":["late_parts.sql","late_parts_open.sql"],"values":[late,open_late],"unit":"demands","explanation":"One definition counts all late demands; the other counts only open jobs.","recommendation":"Use separate named scopes; do not merge."}
    ]

def lineage(truth_id):
    t=engine.truth(truth_id)
    nodes=[]; edges=[]; seen=set()
    def node(id,label,kind,level):
        if id not in seen:
            nodes.append(dict(id=id,label=label,kind=kind,level=level));seen.add(id)
    def edge(a,b,label): edges.append(dict(source=a,target=b,label=label))
    tid="truth:"+truth_id;node(tid,truth_id,"truth",2)
    for r in sql_catalog():
        if r["path"] not in t["evidence"]: continue
        qid="sql:"+r["path"];node(qid,r["path"],"query",1);edge(qid,tid,"supports")
        for stmt in r.get("statements",[]):
            for table in stmt.get("tables",[]):
                name=table.split()[0].strip('"')
                sid="source:"+name;node(sid,name,"source",0);edge(sid,qid,"reads")
    if t["status"]=="published_demo":
        for iid,label in [("api:semantic","Semantic REST API"),("mcp:execute","Truth MCP")]:
            node(iid,label,"interface",3);edge(tid,iid,"serves")
            for cid,clabel in [("consumer:neo","NEO"),("consumer:kiro","Kiro developers"),("consumer:nexus","NEXUS")]:
                node(cid,clabel,"consumer",4);edge(iid,cid,"available to")
    else:
        node("review:queue","Review center","review",3);edge(tid,"review:queue","requires approval")
    return {"nodes":nodes,"edges":edges,"truth":t,"synthetic":True,"note":"Consumers are supported integration paths, not evidence of real usage."}

def job_context(job_id):
    with read_session() as c:
        j=c.execute("SELECT j.*,s.planned_day,s.forecast_day,s.actual_day,w.work_type,w.area,r.mechanics_required,r.tool FROM job j JOIN schedule s ON s.job_id=j.id JOIN work_order w ON w.job_id=j.id JOIN resource_requirement r ON r.job_id=j.id WHERE j.id=?",(job_id,)).fetchone()
        if j is None: raise ValueError("unknown job")
        parts=[dict(r) for r in c.execute("SELECT p.*,o.supplier,o.quantity FROM part p JOIN order_detail o ON o.part_id=p.id WHERE p.job_id=?",(job_id,))]
        quality=[dict(r) for r in c.execute("SELECT * FROM quality WHERE job_id=?",(job_id,))]
        labor=[dict(r) for r in c.execute("SELECT charge,hours,day FROM labor WHERE job_id=?",(job_id,))]
    return {"job":dict(j),"parts":parts,"quality":quality,"labor":labor,"synthetic":True}

def exposure():
    # Scarcity rule is illustrative, not a certified capacity/schedule model.
    with read_session() as c:
        rows=[dict(r) for r in c.execute("""
        WITH supply AS (SELECT cert,SUM(available) n FROM mechanic GROUP BY cert),
        demand AS (SELECT cert,COUNT(*) n FROM job WHERE status='open' GROUP BY cert),
        flags AS (SELECT j.id,j.aircraft_id,
           EXISTS(SELECT 1 FROM part p WHERE p.job_id=j.id AND p.eta_day>p.required_day) late,
           COALESCE(d.n,0)>10*COALESCE(s.n,0) scarce
           FROM job j LEFT JOIN demand d ON d.cert=j.cert LEFT JOIN supply s ON s.cert=j.cert WHERE j.status='open')
        SELECT aircraft_id AS member,COUNT(*) AS open_jobs,SUM(late) AS late_part_jobs,
          SUM(scarce) AS scarce_cert_jobs,SUM(late AND scarce) AS dual_exposed_jobs,
          SUM(late OR scarce) AS exposed_jobs
        FROM flags GROUP BY aircraft_id ORDER BY dual_exposed_jobs DESC,exposed_jobs DESC,member
        """)]
    return {"rows":rows,"rule":"Scarce if global open jobs requiring a certificate exceed 10 × available mechanics with that certificate. Distinct open jobs counted; no time-phased capacity or delivery-risk prediction.","synthetic":True}

def find_api(query=""):
    words=re.findall(r"[a-z0-9]+",query.lower())
    return [x for x in OPS if all(w in (" ".join(str(v) for v in x.values())).lower() for w in words)]

def blueprint(question):
    plan=route(question)
    if plan["kind"]=="unsupported":
        return {"status":"needs_scope","question":question,"message":"No matching approved capability. Request a candidate truth rather than inventing SQL.","catalog":"/v1/studio/truths"}
    if plan["kind"]=="metric":
        args=plan["arguments"];t=engine.truth(args["metric"])
        return {"status":"ready_demo","intent":question,"truth":t,"operation":OPS[0],"request":args,"mcp":{"name":"execute_truth","arguments":args},"python":"import requests\nresult = requests.post(BASE + '/v1/semantic/query', json="+repr(args)+", timeout=15).json()\nassert result['version'] == "+repr(t["version"]),"acceptance":["Check version, scope and unit","Compare REST and MCP outputs at the same snapshot","Reject unsupported grain/filter combinations","Do not infer missing data or publish a candidate"]}
    mapping={"impact":"downstream_impact","certification":"certification_demand","exposure":"constraint_exposure","job":"job_context"}
    tool=mapping[plan["kind"]]
    op=next(x for x in OPS if x["tool"]==tool)
    return {"status":"ready_demo","intent":question,"operation":op,"mcp":{"name":tool,"arguments":plan["arguments"]},"acceptance":["Use the shared operation","Enforce scope and limits","Verify results against fixtures","Document analytical assumptions"]}

def route(question):
    # No raw question in cache keys or stats. Cache only deterministic plans in
    # the public synthetic scope; never provider keys, responses or conversations.
    normalized=" ".join(question.lower().strip().split())
    key=(SCOPE,engine.CONTRACT_FINGERPRINT,"intent-v2",fingerprint(normalized))
    return INTENT_CACHE.run(key,lambda:_route(normalized))

def _route(question):
    q=question.lower().strip();q=re.sub(r"[^a-z0-9 ._-]"," ",q)
    job=re.search(r"sim-\d{3}-j\d{5}",q)
    if job and any(w in q for w in ("downstream","impact","successor","dependen")):
        return {"kind":"impact","arguments":{"job_id":job.group().upper(),"max_nodes":50}}
    if job and any(w in q for w in ("job","context","detail","status")):
        return {"kind":"job","arguments":{"job_id":job.group().upper()}}
    if any(w in q for w in ("risk","exposure","constraint","shortage","scarce","bottleneck")) and ("certif" in q or ("late" in q and "part" in q)):
        return {"kind":"exposure","arguments":{}}
    if ("certif" in q or "qualified" in q) and any(w in q for w in ("available","mechanic","scarce","supply","capacity","shortage")):
        return {"kind":"certification","arguments":{}}
    hits=[]
    for t in engine.catalog():
        if t["status"]!="published_demo":continue
        for alias in [t["id"],*t.get("aliases",[])]:
            if re.search(r"(?<![a-z0-9])"+re.escape(alias.lower())+r"(?![a-z0-9])",q):
                hits.append((len(alias),t["id"]))
    if not hits: return {"kind":"unsupported","arguments":{}}
    # Avoid silently selecting between unrelated explicit metrics.
    ids={x[1] for x in hits}
    best=max(hits)[1]
    if len(ids)>1 and (" and " in q or " vs " in q or " versus " in q):
        return {"kind":"unsupported","arguments":{}}
    t=engine.truth(best)
    grain="aircraft"
    for g in ["job","team","position","program","supplier","cert","severity","area","tool","aircraft"]:
        synonym={"cert":"certification","job":"job"}.get(g,g)
        if re.search(r"\b(?:by|per|each)\s+"+synonym+r"s?\b",q):
            grain=g;break
    if grain not in t["grains"]:return {"kind":"unsupported","arguments":{}}
    filters={}
    aid=re.search(r"sim-\d{3}(?!-j)",q)
    if aid and "aircraft" in t["filters"]:filters["aircraft"]=aid.group().upper()
    team=re.search(r"\bt[0-7]\b",q)
    if team and "team" in t["filters"]:filters["team"]=team.group().upper()
    position=re.search(r"\bposition\s+([0-3])\b",q)
    if position and "position" in t["filters"]:filters["position"]=int(position.group(1))
    return {"kind":"metric","arguments":{"metric":best,"grain":grain,"filters":filters,"limit":50}}

def execute_plan(plan, planner="deterministic"):
    kind=plan.get("kind");args=plan.get("arguments",{})
    trace=[{"stage":"intent_resolution","planner":planner,"plan":plan}]
    if kind=="unsupported":
        return {"answer":"I could not resolve a supported truth and scope. Try a single metric, a known synthetic job ID, or ask about late-part and certification exposure. No SQL was invented or executed.","trace":trace,"rows":[],"synthetic":True}
    if kind=="metric":
        if not isinstance(args,dict) or set(args)-{"metric","grain","filters","limit"}:raise ValueError("invalid metric plan")
        if "metric" not in args: raise ValueError("metric required")
        args={**args,"limit":min(100,int(args.get("limit",50)))}
        t=engine.truth(args["metric"]);trace.append({"stage":"truth_lookup","tool":"get_truth_definition","truth":t})
        result=engine.semantic(**args);trace.append({"stage":"execution","tool":"execute_truth","arguments":args,"rows":len(result["rows"])})
        rows=sorted(result["rows"],key=lambda r:r["value"],reverse=True)
        answer=("No matching rows for the requested scope." if not rows else f"Highest returned {result['grain']}: {rows[0]['member']} — {rows[0]['value']:,.2f} {result['unit']}.")
        if rows and not result["truncated"] and t["id"]!="material.jobs_constrained":answer+=f" Total across returned groups: {sum(r['value'] for r in rows):,.2f} {result['unit']}."
        if result["truncated"]:answer+=" Results are truncated; the highest returned member is not necessarily the global maximum."
        answer+=" "+t["definition"]
        return {"answer":answer,"trace":trace,"rows":rows,"result":result,"evidence":t["evidence"],"synthetic":True}
    if kind=="exposure" and not args:
        r=exposure();trace.append({"stage":"execution","tool":"constraint_exposure","rows":len(r["rows"])});return {"answer":("Highest dual exposure: "+r["rows"][0]["member"]+" ("+str(r["rows"][0]["dual_exposed_jobs"])+" jobs). " if r["rows"] else "")+r["rule"],"trace":trace,"rows":r["rows"],"result":r,"synthetic":True}
    if kind=="certification" and not args:
        r=engine.certification();trace.append({"stage":"execution","tool":"certification_demand","rows":len(r)});return {"answer":"Open-job demand and available mechanic counts by certification. These are not time-phased capacity or a staffing forecast.","trace":trace,"rows":r,"synthetic":True}
    if kind=="impact" and set(args)<={"job_id","max_nodes"} and "job_id" in args:
        r=engine.impact(args["job_id"],min(100,int(args.get("max_nodes",50))));trace.append({"stage":"execution","tool":"downstream_impact","nodes":len(r["nodes"])});return {"answer":f"{len(r['nodes'])-1} downstream jobs returned. "+("Traversal bounded; additional jobs may exist." if r["truncated"] else "Traversal complete."),"trace":trace,"rows":[],"result":r,"synthetic":True}
    if kind=="job" and set(args)=={"job_id"}:
        r=job_context(args["job_id"]);trace.append({"stage":"execution","tool":"job_context"});return {"answer":f"{r['job']['id']} is {r['job']['status']}; {len(r['parts'])} part demands and {len(r['quality'])} quality events recorded.","trace":trace,"rows":[r["job"]],"result":r,"synthetic":True}
    raise ValueError("unsupported or invalid plan")

def call_tool(name,args):
    funcs={"search_truths":search_truths,"get_truth_definition":engine.truth,"execute_truth":engine.semantic,"source_catalog":sources,"get_lineage":lineage,"downstream_impact":engine.impact,"certification_demand":engine.certification,"constraint_exposure":exposure,"find_existing_api":find_api,"developer_blueprint":blueprint,"job_context":job_context}
    spec=next((t for t in TOOLS if t["name"]==name),None)
    if not spec or not isinstance(args,dict) or set(args)-set(spec["parameters"]):raise ValueError("unknown tool or invalid arguments")
    if name=="execute_truth":args={**args,"limit":min(int(args.get("limit",50)),1000)}
    if name=="downstream_impact":args={**args,"max_nodes":min(int(args.get("max_nodes",50)),500)}
    try:return funcs[name](**args)
    except TypeError as exc:raise ValueError("missing or invalid tool arguments") from exc

def overview():
    src=sources(); truths=engine.catalog()
    return {"counts":{"tables":len(src["sources"]),"rows":sum(x["rows"] for x in src["sources"]),"jobs":next(x["rows"] for x in src["sources"] if x["id"]=="job"),"aircraft":next(x["rows"] for x in src["sources"] if x["id"]=="aircraft"),"truths":len(truths),"published":sum(t["status"]=="published_demo" for t in truths),"queries":len(sql_catalog()),"conflicts":len(conflicts()),"operations":len(OPS),"tools":len(TOOLS)},"domains":sorted({x["domain"] for x in src["sources"]}),"exposure":exposure(),"snapshot":"SIM-2026-01","synthetic":True}
