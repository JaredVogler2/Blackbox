def test_hosted_sandbox(monkeypatch):
    from fastapi.testclient import TestClient
    import app as hosted
    monkeypatch.setenv("BLACKBOX_DB",str(hosted._demo_db))
    with TestClient(hosted.app) as c:
        assert "Intelligence Studio" in c.get("/").text
        assert c.get("/studio.js").status_code==200
        assert c.get("/studio.css").status_code==200
        assert c.get("/v1/health").json()["jobs"]==6000
        assert len(c.get("/v1/aircraft").json())==12
        r=c.post("/v1/semantic/query",json={"metric":"labor.rework.actual_hours","grain":"aircraft","filters":{"aircraft":"SIM-001"}})
        assert r.status_code==200 and r.json()["rows"][0]["member"]=="SIM-001"
        assert c.post("/v1/review/labor.rework.open_only",json={"decision":"reject","note":"demo"}).status_code==404
        assert "/v1/review/{truth_id}" not in c.get("/openapi.json").json()["paths"]
        assert c.post("/v1/graph/impact",json={"job_id":"SIM-001-J00000","max_nodes":10}).json()["truncated"]

def test_protocol_mcp(monkeypatch):
    from fastapi.testclient import TestClient
    import app as hosted
    monkeypatch.setenv("BLACKBOX_DB",str(hosted._demo_db))
    with TestClient(hosted.app) as c:
        headers={"Accept":"application/json, text/event-stream","Content-Type":"application/json","MCP-Protocol-Version":"2025-03-26"}
        def rpc(method,params,id=1):
            return c.post("/mcp",headers=headers,json={"jsonrpc":"2.0","id":id,"method":method,"params":params})
        init=rpc("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"test","version":"1"}})
        assert init.status_code==200,init.text
        listed=rpc("tools/list",{})
        assert listed.status_code==200,listed.text
        names=[t["name"] for t in listed.json()["result"]["tools"]]
        assert "execute_truth" in names and "developer_blueprint" in names
        args={"metric":"labor.actual_hours","grain":"aircraft","limit":12}
        called=rpc("tools/call",{"name":"execute_truth","arguments":args})
        assert called.status_code==200,called.text
        result=called.json()["result"]
        assert not result.get("isError"),result
        rest=c.post("/v1/semantic/query",json=args).json()
        if "structuredContent" in result:
            assert result["structuredContent"]==rest or result["structuredContent"].get("result")==rest
        else:
            import json
            assert json.loads(result["content"][0]["text"])==rest


def test_hosted_studio_routes(monkeypatch):
    from fastapi.testclient import TestClient
    import app as hosted
    monkeypatch.setenv("BLACKBOX_DB",str(hosted._demo_db))
    with TestClient(hosted.app) as c:
        for path in ["overview","sources","truths","sql","apis","tools","build","lineage/labor.actual_hours"]:
            r=c.get("/v1/studio/"+path)
            assert r.status_code==200,(path,r.text)
        assert c.get("/v1/studio/overview").json()["counts"]["truths"]==28
        assert c.post("/v1/studio/ask",json={"question":"rework hours by aircraft"}).status_code==200
