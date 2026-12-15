"""Expanded public demo API. No real enterprise access."""
from pathlib import Path
import json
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
    plan=studio.route(req.question) if req.provider=="deterministic" else checked(llm_plan.plan,req.question,req.provider,req.model,x_demo_api_key)
    # A provider proposes an allowlisted plan. The same deterministic engine computes answers.
    return checked(studio.execute_plan,plan,req.provider)
@router.get("/build")
def build():
    p=Path(__file__).resolve().parents[1]/"prompt_build_series"/"manifest.json"
    m=json.loads(p.read_text())
    return {"phases":m["phases"],"mode":"reference playbook; no internal execution yet","reference_status":"implemented synthetic vertical slice; see CI and docs","production_status":"not connected; all enterprise phases pending"}
