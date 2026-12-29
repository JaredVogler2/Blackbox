"""Standalone synthetic loopback service. No import of the public Studio or its environment."""

import hmac
import json
import os
import re
import secrets
import sqlite3
from contextlib import asynccontextmanager
from ipaddress import ip_address
from pathlib import Path
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from graphql import GraphQLError
from pydantic import Field

from reference_implementation import engine
from reference_implementation.db import seed
from reference_implementation.performance import QueryBudgetExceeded, read_session

from . import reads
from .registry import SITE, Draft, Identifier, Input, Publish, Registry, Review

VARS = {
    "read": "BLACKBOX_TOKEN",
    "draft": "BLACKBOX_DRAFT_TOKEN",
    "review": "BLACKBOX_REVIEW_TOKEN",
    "publish": "BLACKBOX_PUBLISH_TOKEN",
}
BEARER = HTTPBearer(auto_error=False)
After = Annotated[int, Query(ge=0, le=2**63 - 1)]
Limit = Annotated[int, Query(ge=1, le=100)]


def configuration():
    keys = {role: os.getenv(name, "") for role, name in VARS.items()}
    neo = os.getenv("NEO_URL", "").rstrip("/")
    if neo:
        match = re.fullmatch(r"http://(?:127\.0\.0\.1|\[::1\]):([0-9]{1,5})", neo)
        if not match or not 1 <= int(match[1]) <= 65535:
            raise RuntimeError("NEO_URL must be an explicit loopback HTTP origin")
        keys["neo"] = os.getenv("NEO_TOKEN", "")
    if len(set(keys.values())) != len(keys) or any(
        not re.fullmatch(r"[!-~]{32,512}", k) for k in keys.values()
    ):
        raise RuntimeError(
            "Provide distinct printable bearer secrets of at least 32 characters for all roles"
        )
    return keys, neo


@asynccontextmanager
async def lifespan(app):
    app.state.keys, app.state.neo = configuration()
    # Isolate the demo from both hosted Studio and the operator's other databases.
    source = Path(os.getenv("BLACKBOX_DB", "build_state/interop/demo.sqlite")).resolve()
    registry = Path(os.getenv("BLACKBOX_REGISTRY", "build_state/interop/registry.sqlite")).resolve()
    if source == registry or (source.exists() and registry.exists() and source.samefile(registry)):
        raise RuntimeError("Use separate synthetic and registry databases")
    if not source.exists():
        seed(source)
    with read_session(source) as c:
        snapshot = c.execute("SELECT snapshot FROM fixture_info").fetchone()
        if not snapshot or not re.fullmatch(r"synthetic-v2-seed42-\d+x\d+", snapshot[0]):
            raise RuntimeError("Only the packaged synthetic fixture is supported")
    app.state.source, app.state.snapshot = source, snapshot[0]
    app.state.registry = Registry(registry)
    try:
        yield
    finally:
        app.state.keys.clear()


def traceparent(incoming):
    parsed = re.fullmatch(r"00-([a-f0-9]{32})-([a-f0-9]{16})-([a-f0-9]{2})", incoming)
    if parsed and int(parsed[1], 16) and int(parsed[2], 16):
        return f"00-{parsed[1]}-{secrets.token_hex(8)}-{parsed[3]}"
    return f"00-{secrets.token_hex(16)}-{secrets.token_hex(8)}-01"


def guard(role):
    def require(
        request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(BEARER)]
    ):
        value = credentials.credentials.encode() if credentials else b""
        if not hmac.compare_digest(request.app.state.keys[role].encode(), value):
            raise HTTPException(403, "This credential cannot perform this operation")

    return [Depends(require)]


def create_app():
    app = FastAPI(
        title="BLACKBOX synthetic interoperability",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def protect(request: Request, call_next):
        request.state.trace = traceparent(request.headers.get("traceparent", ""))
        try:
            local = request.client and ip_address(request.client.host).is_loopback
        except ValueError:
            local = False
        values = request.headers.getlist("authorization")
        scheme, _, token = values[0].partition(" ") if len(values) == 1 else ("", "", "")
        authorized = scheme.lower() == "bearer" and any(
            hmac.compare_digest(token.encode(), request.app.state.keys[role].encode()) for role in VARS
        )
        if not local:
            response = JSONResponse({"detail": "Loopback only"}, 403)
        elif not authorized:
            response = JSONResponse(
                {"detail": "Authentication required"}, 401, headers={"WWW-Authenticate": "Bearer"}
            )
        elif request.url.path == "/openapi.json" and token != request.app.state.keys["read"]:
            response = JSONResponse({"detail": "Read access required"}, 403)
        elif request.method == "POST" and not re.fullmatch(
            r"[1-9][0-9]{0,4}", request.headers.get("content-length", "")
        ):
            response = JSONResponse({"detail": "Send JSON with a bounded content length"}, 413)
        elif request.method == "POST" and int(request.headers["content-length"]) > 32768:
            response = JSONResponse({"detail": "Request exceeds 32 KiB"}, 413)
        else:
            response = await call_next(request)
        response.headers["traceparent"] = request.state.trace
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse({"detail": "Invalid request. Check the synthetic API schema."}, 422)

    @app.exception_handler(QueryBudgetExceeded)
    @app.exception_handler(sqlite3.Error)
    async def unavailable(request, exc):
        return JSONResponse({"detail": "Synthetic storage unavailable or busy"}, 503)

    @app.get("/v1/about", dependencies=guard("read"))
    def about():
        return {
            "name": "BLACKBOX",
            "version": app.version,
            "site": SITE,
            "synthetic": True,
            "enterprise_connected": False,
            "snapshot": app.state.snapshot,
            "interfaces": dict(
                truths="/v1/truths",
                semantic="/v1/semantic/query",
                graphql="/graphql",
                knowledge="/v1/knowledge",
                events="/v1/events",
                audit="/v1/audit",
                drafts="/v1/drafts",
                openapi="/openapi.json",
                **({"neo": "/v1/ask"} if app.state.neo else {}),
            ),
        }

    @app.get("/v1/truths", dependencies=guard("read"))
    def truths():
        return engine.catalog()

    @app.get("/v1/truths/{truth_id}", dependencies=guard("read"))
    def lookup(truth_id: Identifier):
        return reads.truth(truth_id)

    @app.post("/v1/semantic/query", dependencies=guard("read"))
    def query(body: reads.Query):
        return reads.semantic(app.state.source, body)

    @app.post("/graphql", dependencies=guard("read"))
    def graphql(body: reads.GraphRequest):
        try:
            return reads.graphql(app.state.source, body)
        except (GraphQLError, RecursionError):
            return JSONResponse({"errors": [{"message": "Invalid or unsupported bounded read query"}]}, 400)

    @app.post("/v1/drafts", dependencies=guard("draft"), status_code=201)
    def draft(body: Draft, request: Request):
        return app.state.registry.create(body, request.state.trace)

    @app.get("/v1/drafts/{draft_id}", dependencies=guard("read"))
    def inspect(draft_id: Identifier):
        return app.state.registry.get(draft_id)

    @app.post("/v1/drafts/{draft_id}/review", dependencies=guard("review"))
    def review(draft_id: Identifier, body: Review, request: Request):
        return app.state.registry.transition(draft_id, body, request.state.trace)

    @app.post("/v1/drafts/{draft_id}/publish", dependencies=guard("publish"))
    def publish(draft_id: Identifier, body: Publish, request: Request):
        return app.state.registry.transition(draft_id, body, request.state.trace)

    @app.get("/v1/knowledge", dependencies=guard("read"))
    def knowledge():
        return app.state.registry.export()

    @app.get("/v1/audit", dependencies=guard("read"))
    def audit(after: After = 0, limit: Limit = 100):
        return app.state.registry.page(False, after, limit)

    @app.get("/v1/events", dependencies=guard("read"))
    def events(after: After = 0, limit: Limit = 100):
        return app.state.registry.page(True, after, limit)

    @app.post("/v1/ask", dependencies=guard("read"))
    def ask(body: Ask, request: Request):
        if not app.state.neo:
            raise HTTPException(404, "NEO is disabled")
        return ask_neo(app.state.neo, app.state.keys["neo"], body.question, request.state.trace)

    return app


class Ask(Input):
    question: str = Field(min_length=1, max_length=500)


def ask_neo(origin, token, question, trace):
    headers = {"Authorization": f"Bearer {token}", "traceparent": trace, "Accept-Encoding": "identity"}
    try:
        with (
            httpx.Client(timeout=5, follow_redirects=False, trust_env=False) as client,
            client.stream(
                "POST", origin + "/v1/ask", headers=headers, json={"question": question}
            ) as response,
        ):
            response.raise_for_status()
            body = bytearray()
            for chunk in response.iter_bytes():
                body.extend(chunk)
                if len(body) > 131072:
                    raise ValueError
        answer = json.loads(body)
        if not isinstance(answer, dict) or not isinstance(answer.get("answer"), str):
            raise TypeError
        if answer.get("synthetic", True) is not True:
            raise ValueError
        return {
            k: answer[k] for k in ("answer", "citations", "plan_id", "revision", "synthetic") if k in answer
        }
    except (TypeError, ValueError, RecursionError, httpx.HTTPError):
        raise HTTPException(502, "Could not obtain a synthetic answer from NEO") from None


app = create_app()
