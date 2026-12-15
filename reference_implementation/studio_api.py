"""Expanded public demo API. No real enterprise access."""
from pathlib import Path
import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from . import performance
from typing import Literal
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field, ConfigDict
from . import studio, llm_plan

router=APIRouter(prefix="/v1/studio",tags=["BlackBox Studio"])
class Ask(BaseModel):
    model_config=ConfigDict(extra="forbid")
    question:str=Field(min_length=1,max_length=1200)
    provider:Literal["deterministic","openai","anthropic"]="deterministic"
    model:str=Field(default="",max_length=100)
class ToolCall(BaseModel):
    model_config=ConfigDict(extra="forbid")
    name:str=Field(max_length=80)
    arguments:dict=Field(default_factory=dict)
class Blueprint(BaseModel):
    question:str=Field(min_length=1,max_length=1200)

def checked(fn,*args):
    try:return fn(*args)
    except (ValueError,TypeError,KeyError,OverflowError) as e:raise HTTPException(400,"Invalid or unsupported request: "+str(e)[:300]) from None
@router.get("/overview")
def overview():return studio.overview()
@router.get("/sources")
def sources():return studio.sources()
@router.get("/truths")
def truths(query:str=""):return studio.search_truths(query[:120])
@router.get("/sql")
def sql():return {"queries":studio.sql_catalog(),"conflicts":studio.conflicts(),"note":"Fictional fixtures, parsed not executed. Comparisons use fixed trusted queries."}
@router.get("/lineage/{truth_id}")
def lineage(truth_id:str):return checked(studio.lineage,truth_id)
@router.get("/jobs/{job_id}")
def job(job_id:str):return checked(studio.job_context,job_id)
@router.get("/exposure")
def exposure():return studio.exposure()
@router.get("/apis")
def apis():return studio.OPS
@router.get("/tools")
def tools():return studio.TOOLS
@router.post("/tools/call")
def tool(req:ToolCall):return checked(studio.call_tool,req.name,req.arguments)
@router.post("/blueprint")
def blueprint(req:Blueprint):return checked(studio.blueprint,req.question)
@router.post("/ask")
def ask(req:Ask,x_demo_api_key:str|None=Header(default=None)):
    start=time.perf_counter()
    plan=studio.route(req.question) if req.provider=="deterministic" else checked(llm_plan.plan,req.question,req.provider,req.model,x_demo_api_key)
    planned=time.perf_counter()
    # Explicit provider selection is honored; default deterministic mode has no model calls.
    result=checked(studio.execute_plan,plan,req.provider)
    done=time.perf_counter()
    result["timing_ms"]={"intent":round((planned-start)*1000,3),"execution_and_answer":round((done-planned)*1000,3),"total":round((done-start)*1000,3)}
    return result
@router.get("/build")
def build():
    p=Path(__file__).resolve().parents[1]/"prompt_build_series"/"manifest.json"
    m=json.loads(p.read_text())
    return {"phases":m["phases"],"mode":"reference playbook; no internal execution yet","reference_status":"implemented synthetic vertical slice; see CI and docs","production_status":"not connected; all enterprise phases pending"}

class BatchItem(BaseModel):
    model_config=ConfigDict(extra="forbid")
    metric:str=Field(max_length=200)
    grain:str="aircraft"
    filters:dict[str,str|int]=Field(default_factory=dict)
    limit:int=Field(default=100,ge=1,le=1000)
class Batch(BaseModel):
    model_config=ConfigDict(extra="forbid")
    operations:list[BatchItem]=Field(min_length=1,max_length=8)

# Reuse a bounded global executor instead of creating a thread pool per request.
_BATCH_POOL=ThreadPoolExecutor(max_workers=4,thread_name_prefix="blackbox-batch")
_BATCH_SLOTS=threading.BoundedSemaphore(2)
@router.post("/batch")
def batch(req:Batch):
    def execute(item):
        try:return {"ok":True,"result":studio.engine.semantic(**item.model_dump())}
        except (ValueError,performance.QueryBudgetExceeded) as e:return {"ok":False,"error":str(e)}
    # This endpoint is for independent queries against the static demo fixture;
    # production requires one pinned consistent snapshot and a request admission budget.
    if not _BATCH_SLOTS.acquire(blocking=False):raise performance.QueryBudgetExceeded("Batch concurrency budget exceeded")
    try:return {"results":list(_BATCH_POOL.map(execute,req.operations)),"synthetic":True}
    finally:_BATCH_SLOTS.release()

@router.get("/performance")
def performance_info():return performance.info()
