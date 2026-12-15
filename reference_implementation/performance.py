"""Bounded, process-local synthetic caches and read budgets.

Not an authorization implementation. Real deployments MUST use access-scoped keys
derived from verified identities and immutable source/contract release IDs.
"""
import hashlib
import json
import os
import sqlite3
import threading
import time
from collections import OrderedDict, Counter
from contextlib import contextmanager, closing
from functools import lru_cache
from pathlib import Path

SCOPE="public-fictional-demo-v1"
class QueryBudgetExceeded(RuntimeError):
    pass

class BoundedCache:
    def __init__(self,max_entries=256,max_bytes=16*1024*1024,ttl=120,max_item=256*1024):
        self.max_entries=max_entries;self.max_bytes=max_bytes;self.ttl=ttl;self.max_item=max_item
        self.lock=threading.RLock();self.data=OrderedDict();self.bytes=0;self.stats=Counter()
        self.stripes=[threading.Lock() for _ in range(64)]
    def _remove(self,key):
        _,value=self.data.pop(key);self.bytes-=len(value)
    def _get(self,key):
        with self.lock:
            v=self.data.get(key)
            if v is None:return None
            if v[0]<=time.monotonic():
                self._remove(key);return None
            self.data.move_to_end(key);return json.loads(v[1])
    def run(self,key,compute,valid=lambda:True):
        cached=self._get(key)
        if cached is not None:
            with self.lock:self.stats["hits"]+=1
            return cached
        # Single flight per stripe; different keys can run concurrently.
        stripe=self.stripes[hash(key)%len(self.stripes)]
        if not stripe.acquire(timeout=5):raise QueryBudgetExceeded("Cache compute queue busy")
        try:
            cached=self._get(key)
            if cached is not None:
                with self.lock:self.stats["coalesced_hits"]+=1
                return cached
            with self.lock:self.stats["misses"]+=1
            result=compute()
            blob=json.dumps(result,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
            if len(blob)<=min(self.max_item,self.max_bytes) and valid():
                with self.lock:
                    if key in self.data:self._remove(key)
                    self.data[key]=(time.monotonic()+self.ttl,blob);self.bytes+=len(blob)
                    while len(self.data)>self.max_entries or self.bytes>self.max_bytes:
                        self._remove(next(iter(self.data)));self.stats["evictions"]+=1
            else:
                with self.lock:self.stats["bypassed"]+=1
            return result
        finally:stripe.release()
    def clear(self):
        with self.lock:self.data.clear();self.bytes=0;self.stats.clear()
    def info(self):
        with self.lock:return {"entries":len(self.data),"bytes":self.bytes,"max_entries":self.max_entries,"max_bytes":self.max_bytes,"ttl_seconds":self.ttl,**{k:self.stats[k] for k in ("hits","misses","coalesced_hits","evictions","bypassed")}}

RESULT_CACHE=BoundedCache()
INTENT_CACHE=BoundedCache(max_entries=512,max_bytes=2*1024*1024,ttl=300,max_item=8192)
GRAPH_CACHE=BoundedCache(max_entries=128,max_bytes=8*1024*1024,ttl=120)
READ_SLOTS=threading.BoundedSemaphore(8)

def signature(path):
    """Conservative reference invalidation on file identity/change including WAL.
    Not a substitute for authoritative version/CDC and atomic snapshot serving."""
    p=Path(path).resolve()
    def stat(x):
        try:
            s=x.stat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        except FileNotFoundError:return None
    return (str(p),stat(p),stat(Path(str(p)+"-wal")))

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()

@contextmanager
def read_session(path=None,timeout=5):
    from .db import db_path
    p=Path(path or db_path()).resolve()
    start=time.monotonic();deadline=start+timeout
    if not READ_SLOTS.acquire(timeout=min(timeout,2)):
        raise QueryBudgetExceeded("Read concurrency budget exceeded")
    try:
        with closing(sqlite3.connect(p.as_uri()+"?mode=ro",uri=True,timeout=max(.01,deadline-time.monotonic()))) as c:
            c.row_factory=sqlite3.Row
            c.execute("PRAGMA query_only=ON")
            c.set_progress_handler(lambda:int(time.monotonic()>=deadline),1000)
            try:
                yield c
            except sqlite3.OperationalError as e:
                if "interrupt" in str(e).lower() or "locked" in str(e).lower():
                    raise QueryBudgetExceeded("Synthetic source read exceeded its budget") from None
                raise
    finally:READ_SLOTS.release()

def info():
    return {"mode":"process-local synthetic reference; not shared across workers","scope":SCOPE,"read_concurrency":8,"query_budget_seconds":5,"result_cache":RESULT_CACHE.info(),"intent_cache":INTENT_CACHE.info(),"graph_cache":GRAPH_CACHE.info(),"note":"Cache counts reset on worker restart. No question text, filter values or credentials are exposed."}

def install_http_observability(app):
    from fastapi import Request
    from fastapi.responses import JSONResponse
    @app.exception_handler(QueryBudgetExceeded)
    async def timeout_handler(request:Request,exc:QueryBudgetExceeded):
        return JSONResponse({"detail":str(exc),"retryable":True},status_code=503,headers={"Retry-After":"1"})
    @app.middleware("http")
    async def timing(request:Request,call_next):
        start=time.perf_counter()
        response=await call_next(request)
        response.headers["Server-Timing"]="blackbox;dur=%.3f"%((time.perf_counter()-start)*1000)
        return response
