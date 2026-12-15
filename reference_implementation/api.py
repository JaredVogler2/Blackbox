from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from . import engine

app=FastAPI(title="BlackBox | Synthetic Reference",version="0.1.0",description="Local-only fictional demonstration. No enterprise authorization implemented.")

class Query(BaseModel):
    metric: str
    grain: str="aircraft"
    filters: dict[str,str|int]=Field(default_factory=dict)
    limit: int=Field(default=1000,ge=1,le=5000)

class Impact(BaseModel):
    job_id: str
    max_nodes: int=Field(default=1000,ge=1,le=5000)

class Review(BaseModel):
    decision: str
    note: str
    expected_revision: int=Field(default=0,ge=0)

def checked(fn,*args,**kwargs):
    try:
        return fn(*args,**kwargs)
    except ValueError as exc:
        raise HTTPException(400,str(exc)) from exc

@app.get("/",response_class=HTMLResponse,include_in_schema=False)
def home():
    return Path(__file__).with_name("dashboard.html").read_text()

@app.get("/v1/health")
def health():
    return {"status":"ok","mode":"synthetic-only"}

@app.get("/v1/truths")
def truths():
    return engine.catalog()

@app.get("/v1/truths/{truth_id}")
def get_truth(truth_id:str):
    return checked(engine.truth,truth_id)

@app.post("/v1/semantic/query")
def query(req:Query):
    return checked(engine.semantic,**req.model_dump())

@app.get("/v1/aircraft")
def get_aircraft():
    return engine.aircraft()

@app.get("/v1/resources/certification")
def get_certification():
    return engine.certification()

@app.post("/v1/graph/impact")
def graph(req:Impact):
    return checked(engine.impact,**req.model_dump())

@app.get("/v1/review")
def queue():
    return engine.review_queue()

@app.post("/v1/review/{truth_id}")
def review(truth_id:str,req:Review):
    return checked(engine.review,truth_id,**req.model_dump())

# Expanded Studio endpoints use the same local database.
from .studio_api import router as studio_router
app.include_router(studio_router)

from .performance import install_http_observability
install_http_observability(app)
