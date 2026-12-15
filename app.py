"""Vercel-hosted, read-only synthetic sandbox using the reference engine.

A private temporary fixture is seeded on each worker; no durable server writes.
Browser review notes never leave the browser. No enterprise connectors are loaded.
"""
import os
import tempfile
from pathlib import Path
from fastapi import FastAPI, APIRouter
from fastapi.routing import APIRoute
from fastapi.responses import HTMLResponse
from reference_implementation.db import seed
from reference_implementation.api import app as local_app

_fixture = tempfile.TemporaryDirectory(prefix="blackbox-demo-")
_demo_db = seed(Path(_fixture.name) / "demo.sqlite", aircraft=10, jobs=100)
os.environ["BLACKBOX_DB"] = str(_demo_db)

app = FastAPI(title="BlackBox | Hosted Synthetic Sandbox", version="0.2.0",
              description="Fictional data only. Read-only REST interfaces using the same reference engine; candidate reviews remain browser-local.")
routes = [
    route for route in local_app.routes
    if isinstance(route, APIRoute) and route.path not in ("/", "/v1/health", "/v1/review/{truth_id}")
]
app.include_router(APIRouter(routes=routes))

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return (Path(__file__).parent / "reference_implementation" / "dashboard_hosted.html").read_text(encoding="utf-8")

@app.get("/v1/health")
def health():
    return {"status": "ok", "mode": "hosted-synthetic-only", "aircraft": 10,
            "jobs": 1000, "review_persistence": "browser-local", "enterprise_connected": False}
