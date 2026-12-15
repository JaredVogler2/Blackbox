"""Fail-closed internal-only release helper. No production content shipped in this repo."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path,PurePosixPath
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[2]
DIST=ROOT/"dist"/"posit"
SPEC=ROOT/"deployment"/"posit"/"release.json"

def require(condition,message):
    if not condition:raise SystemExit(message)
def env(name):
    value=os.environ.get(name)
    require(bool(value),f"Missing required variable {name}")
    return value
def commit():
    return subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
def protected():
    require(os.environ.get("BLACKBOX_ENABLE_INTERNAL_DEPLOYMENTS")=="true","Internal deployment is disabled")
    require(os.environ.get("CI_COMMIT_REF_PROTECTED")=="true","Protected GitLab ref required")
    require(env("CI_COMMIT_BRANCH")==env("CI_DEFAULT_BRANCH"),"Default branch required")
    require(commit()==env("CI_COMMIT_SHA"),"Commit does not match CI")
def safe_path(s):
    p=PurePosixPath(s)
    require(not p.is_absolute() and p.parts and all(x not in (".","..","") for x in p.parts),"Unsafe bundle path")
    require(not any(x.startswith(".") or x.lower() in {"sql_reference","context","review_queue","build_state","node_modules","__pycache__"} for x in p.parts),"Excluded bundle path")
    require(p.suffix.lower() in {".py",".sql",".json",".yaml",".yml",".toml",".txt",".html",".css",".js",".md"},"Unsupported bundle extension")
    require(not re.search(r"(?:secret|credential|token|password|private.?key)",p.name,re.I),"Sensitive filename rejected")
    return p
def digest(data):return hashlib.sha256(data).hexdigest()
def package():
    protected()
    require(SPEC.is_file(),"No approved internal release.json; finish phases 21/25 first")
    spec=json.loads(SPEC.read_text())
    require(spec.get("schema_version")==1,"Unknown release schema")
    services=spec.get("services",[])
    require(len(services)==2 and {s["name"] for s in services}=={"api","mcp"},"Exactly api and mcp services required")
    if DIST.exists():shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    manifest={"commit":commit(),"services":[]}
    for svc in services:
        name=svc["name"];entry=svc["entrypoint"]
        require(bool(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*:[A-Za-z_][A-Za-z0-9_]*",entry)),"Invalid entrypoint")
        files={}
        require(bool(svc["files"]),"Explicit approved files required")
        for src,dst in svc["files"].items():
            src=safe_path(src);dst=safe_path(dst)
            require(src.parts[0]=="production","Only reviewed production/ source files may be packaged")
            require(str(dst) not in files,"Duplicate bundle destination")
            # Git object from exact reviewed commit, not a changed working directory.
            mode=subprocess.check_output(["git","ls-tree","HEAD","--",str(src)],cwd=ROOT,text=True).split()
            require(mode and mode[0] in {"100644","100755"},"Only tracked regular files allowed")
            data=subprocess.check_output(["git","show","HEAD:"+str(src)],cwd=ROOT)
            p=DIST/name/str(dst);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
            files[str(dst)]=digest(data)
        require("requirements.txt" in files,"Approved pinned requirements.txt required")
        require(entry.split(":")[0].replace(".","/")+".py" in files or entry.split(":")[0].replace(".","/")+"/__init__.py" in files,"Entrypoint module missing")
        manifest["services"].append({"name":name,"entrypoint":entry,"files":files})
    (DIST/"manifest.json").write_text(json.dumps(manifest,indent=2))
    print("Packaged reviewed commit; file hashes recorded. No deployment executed.")
def verify():
    protected()
    manifest=json.loads((DIST/"manifest.json").read_text())
    require(manifest["commit"]==commit(),"Release artifact commit mismatch")
    require(len(manifest["services"])==2 and {s["name"] for s in manifest["services"]}=={"api","mcp"},"Invalid service manifest")
    for svc in manifest["services"]:
        root=DIST/svc["name"]
        actual={str(p.relative_to(root)):digest(p.read_bytes()) for p in root.rglob("*") if p.is_file() and not p.is_symlink()}
        require(actual==svc["files"],"Release artifact checksum/file inventory mismatch")
    print("Release artifact verified")
    return manifest
def approved_runtime():
    require(env("CI_ENVIRONMENT_NAME") in {"staging","production"},"Protected environment required")
    require(urlparse(env("CONNECT_SERVER")).scheme=="https","TLS Connect server required")
    env("CONNECT_API_KEY")
    require(os.environ.get("CONNECT_INSECURE","").lower() not in {"true","1","yes"},"TLS verification cannot be disabled")
def deploy():
    manifest=verify();approved_runtime()
    guids={s["name"]:env("BLACKBOX_"+s["name"].upper()+"_CONTENT_GUID") for s in manifest["services"]}
    require(len(set(guids.values()))==2,"Distinct API and MCP GUIDs required")
    for svc in manifest["services"]:
        name=svc["name"]
        # Existing approved content only. Server and key read by rsconnect from
        # protected environment variables, never printed or passed as arguments.
        subprocess.run(["rsconnect","deploy","fastapi","--guid",guids[name],"--entrypoint",svc["entrypoint"],str(DIST/name)],check=True,cwd=ROOT)
    print("Connect deployment command completed. Separate smoke/approval gates remain.")
def smoke():
    verify();approved_runtime()
    import httpx
    api=env("BLACKBOX_API_BASE").rstrip("/")
    mcp=env("BLACKBOX_MCP_URL")
    require(urlparse(api).scheme=="https" and urlparse(mcp).scheme=="https","TLS smoke endpoints required")
    # Separate least-privilege runtime token; never use deploy key for query calls.
    headers={"Authorization":"Bearer "+env("BLACKBOX_SMOKE_TOKEN")}
    # Internal implementation must expose this explicit readiness contract with
    # version, source reachability and auth policy verification; no demo fallback.
    with httpx.Client(timeout=20,headers=headers,follow_redirects=False) as client:
        r=client.get(api+"/v1/health");r.raise_for_status();h=r.json()
        require(h.get("release_commit")==commit() and h.get("ready") is True and h.get("enterprise_connected") is True,"Readiness or commit verification failed")
        unauth=httpx.get(api+"/v1/truths",timeout=10,follow_redirects=False)
        require(unauth.status_code in (401,403),"Unauthenticated truth catalog did not fail closed")
        r=client.post(mcp,headers={"Accept":"application/json, text/event-stream"},json={"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"blackbox-release-smoke","version":"1"}}})
        r.raise_for_status()
        if "application/json" in r.headers.get("content-type",""):data=r.json()
        else:
            line=next((x for x in r.text.splitlines() if x.startswith("data:")),None)
            require(line is not None,"No MCP initialization response");data=json.loads(line[5:])
        require("protocolVersion" in data.get("result",{}),"MCP initialization failed")
    print("Readiness, denied unauthenticated catalog and MCP handshake passed; internal parity/load gates also required")
if __name__=="__main__":
    require(len(sys.argv)==2 and sys.argv[1] in {"package","verify","deploy","smoke"},"Usage: release.py package|verify|deploy|smoke")
    globals()[sys.argv[1]]()
