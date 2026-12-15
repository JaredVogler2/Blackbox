"""Actual MCP SDK server, shared tools for local and hosted synthetic sandbox."""
import os
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from . import studio, engine

def make_server(hosts=None):
    hosts=hosts or ["127.0.0.1:*","localhost:*"]
    security=TransportSecuritySettings(enable_dns_rebinding_protection=True,allowed_hosts=hosts,allowed_origins=["https://"+h for h in hosts if "*" not in h]+["http://localhost:*","http://127.0.0.1:*"])
    m=FastMCP("BlackBox Synthetic Intelligence",host="127.0.0.1",port=8001,stateless_http=True,json_response=True,transport_security=security)
    @m.tool()
    def search_truths(query:str="")->list[dict]:
        """Discover definitions and aliases; candidates are not executable."""
        return studio.search_truths(query[:120])
    @m.tool()
    def get_truth_definition(truth_id:str)->dict:
        """Return versioned contract, evidence and supported scope."""
        return engine.truth(truth_id)
    @m.tool()
    def execute_truth(metric:str,grain:str="aircraft",filters:dict[str,str|int]|None=None,limit:int=50)->dict:
        """Execute a published synthetic truth; results capped at 1000 groups."""
        return studio.call_tool("execute_truth",{"metric":metric,"grain":grain,"filters":filters or {},"limit":limit})
    @m.tool()
    def source_catalog()->dict:
        """Discover fictional schemas, grain, keys and relationships."""
        return studio.sources()
    @m.tool()
    def get_lineage(truth_id:str)->dict:
        """Trace sources, query fixtures, contract, APIs and MCP."""
        return studio.lineage(truth_id)
    @m.tool()
    def downstream_impact(job_id:str,max_nodes:int=50)->dict:
        """Traverse downstream job dependencies, capped at 500 nodes."""
        return studio.call_tool("downstream_impact",{"job_id":job_id,"max_nodes":max_nodes})
    @m.tool()
    def certification_demand()->list[dict]:
        """Compare global open job counts and available mechanics by certificate."""
        return engine.certification()
    @m.tool()
    def constraint_exposure()->dict:
        """Return distinct open jobs exposed to illustrative material and resource constraints."""
        return studio.exposure()
    @m.tool()
    def find_existing_api(query:str="")->list[dict]:
        """Search reusable REST operations."""
        return studio.find_api(query[:120])
    @m.tool()
    def developer_blueprint(question:str)->dict:
        """Generate a consumer integration plan using approved synthetic contracts."""
        return studio.blueprint(question[:1200])
    @m.tool()
    def job_context(job_id:str)->dict:
        """Get cross-domain context for a synthetic job."""
        return studio.job_context(job_id)
    return m

mcp=make_server()
app=mcp.streamable_http_app()

class HostedMCP:
    """One stateless SDK manager per request; does not rely on a serverless lifespan."""
    async def __call__(self,scope,receive,send):
        hosts=["blackbox-roan-zeta.vercel.app","blackbox-jaredvogler2s-projects.vercel.app","blackbox-git-main-jaredvogler2s-projects.vercel.app","testserver","localhost:*","127.0.0.1:*"]
        for env in ("VERCEL_URL","VERCEL_PROJECT_PRODUCTION_URL","VERCEL_BRANCH_URL"):
            if os.getenv(env):hosts.append(os.environ[env])
        instance=make_server(hosts)
        http_app=instance.streamable_http_app()
        async with instance.session_manager.run():
            await http_app(scope,receive,send)

if __name__=="__main__":
    mcp.run(transport="stdio")
