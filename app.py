"""Vercel synthetic sandbox. Uses the shared reference engine and stateless MCP."""
import os
import tempfile
from pathlib import Path
from fastapi import FastAPI, APIRouter
from fastapi.routing import APIRoute
from fastapi.responses import HTMLResponse, FileResponse
from starlette.routing import Route
from reference_implementation.db import seed
from reference_implementation.api import app as local_app
from reference_implementation.mcp_server import HostedMCP
from reference_implementation.studio_api import router as studio_router

_fixture=tempfile.TemporaryDirectory(prefix="blackbox-studio-")
_demo_db=seed(Path(_fixture.name)/"demo.sqlite",aircraft=12,jobs=500)
os.environ["BLACKBOX_DB"]=str(_demo_db)
ROOT=Path(__file__).parent/"reference_implementation"

app=FastAPI(title="BlackBox | Intelligence Studio",version="1.1.0",description="Synthetic-only read-only data; browser-local candidate reviews. Shared REST and MCP engine.")
routes=[r for r in local_app.routes if isinstance(r,APIRoute) and r.path not in ("/","/v1/health","/v1/review/{truth_id}") and not r.path.startswith("/v1/studio/")]
app.include_router(APIRouter(routes=routes))
app.include_router(studio_router)

@app.get("/",response_class=HTMLResponse,include_in_schema=False)
def home():return (ROOT/"studio.html").read_text(encoding="utf-8")

@app.get("/studio.js",include_in_schema=False)
def js():return FileResponse(ROOT/"studio.js",media_type="text/javascript")

@app.get("/studio.css",include_in_schema=False)
def css():return FileResponse(ROOT/"studio.css",media_type="text/css")

@app.get("/v1/health")
def health():return {"status":"ok","mode":"hosted-synthetic-only","aircraft":12,"jobs":6000,"review_persistence":"browser-local","enterprise_connected":False,"mcp_path":"/mcp","acp":"local client only; hosted trace simulation"}

app.router.routes.append(Route("/mcp",endpoint=HostedMCP(),methods=["POST","GET","DELETE"]))

from reference_implementation.performance import install_http_observability
install_http_observability(app)
