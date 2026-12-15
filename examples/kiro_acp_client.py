"""Optional LOCAL ACP client example. No enterprise credentials or hosted subprocess.

Run only with an approved signed-in Kiro CLI and an isolated approved workspace.
This example denies all agent-initiated permissions and unsupported callbacks.
ACP capability/version compatibility must be checked against the installed CLI.
"""
import argparse
import json
import queue
import subprocess
import threading
import time
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--enable",action="store_true",help="Explicitly start your installed Kiro CLI")
    p.add_argument("--cwd",required=True)
    p.add_argument("--mcp-url",default="http://127.0.0.1:8001/mcp")
    p.add_argument("--question",default="Use BlackBox MCP to show actual rework hours by aircraft.")
    p.add_argument("--timeout",type=int,default=90)
    a=p.parse_args()
    if not a.enable:p.error("Use --enable only in an approved local workspace")
    cwd=str(Path(a.cwd).resolve(strict=True))
    if not a.mcp_url.startswith(("http://127.0.0.1:","http://localhost:","https://")):p.error("Use localhost HTTP or an approved HTTPS MCP endpoint")
    proc=subprocess.Popen(["kiro-cli","acp"],cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    messages=queue.Queue()
    def read():
        for line in proc.stdout:
            try:messages.put(json.loads(line))
            except json.JSONDecodeError:continue
        messages.put(None)
    threading.Thread(target=read,daemon=True).start()
    def send(obj):
        proc.stdin.write(json.dumps(obj,separators=(",",":"))+"\n");proc.stdin.flush()
    counter=0
    def request(method,params):
        nonlocal counter
        counter+=1;rid=counter
        send({"jsonrpc":"2.0","id":rid,"method":method,"params":params})
        until=time.monotonic()+a.timeout
        while True:
            try:m=messages.get(timeout=max(0.01,until-time.monotonic()))
            except queue.Empty:raise TimeoutError(method)
            if m is None:raise RuntimeError("Kiro exited; check installation/sign-in")
            if "method" in m:
                if "id" in m:
                    if m["method"]=="session/request_permission":
                        send({"jsonrpc":"2.0","id":m["id"],"result":{"outcome":{"outcome":"cancelled"}}})
                    else:send({"jsonrpc":"2.0","id":m["id"],"error":{"code":-32601,"message":"Client callback not supported"}})
                elif m["method"]=="session/update":
                    # Print only text chunks, not opaque metadata or credentials.
                    u=m.get("params",{}).get("update",{})
                    if u.get("sessionUpdate")=="agent_message_chunk":print(u.get("content",{}).get("text",""),end="",flush=True)
                continue
            if m.get("id")==rid:
                if "error" in m:raise RuntimeError("ACP request failed: "+method+"; inspect approved local CLI diagnostics")
                return m.get("result",{})
    try:
        init=request("initialize",{"protocolVersion":1,"clientCapabilities":{},"clientInfo":{"name":"blackbox-local-example","version":"1.0"}})
        if init.get("protocolVersion")!=1:raise RuntimeError("ACP version mismatch; adapt to advertised protocol")
        caps=init.get("agentCapabilities",{})
        if not caps.get("mcpCapabilities",{}).get("http",False):raise RuntimeError("Agent does not advertise MCP HTTP support; use approved stdio configuration or adapt")
        session=request("session/new",{"cwd":cwd,"mcpServers":[{"name":"blackbox","type":"http","url":a.mcp_url,"headers":[]}]})
        result=request("session/prompt",{"sessionId":session["sessionId"],"prompt":[{"type":"text","text":a.question}]})
        print("\nStop reason:",result.get("stopReason","unknown"))
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=="__main__":main()
