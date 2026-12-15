"""MCP v1 SDK; run locally via stdio or Streamable HTTP. Demo only."""
from mcp.server.fastmcp import FastMCP
from . import engine

mcp=FastMCP("BlackBox Synthetic Truths",host="127.0.0.1",port=8001,stateless_http=True,json_response=True)

@mcp.tool()
def search_truths(query:str="")->list[dict]:
    """Discover candidate and synthetic published definitions by literal terms."""
    words=query.lower().replace("_"," ").replace("."," ").split()
    return [t for t in engine.catalog() if all(w in (t["id"]+" "+t["definition"]).lower().replace("_"," ").replace("."," ") for w in words)]

@mcp.tool()
def get_truth_definition(truth_id:str)->dict:
    """Return definition, status, version, evidence and supported dimensions."""
    return engine.truth(truth_id)

@mcp.tool()
def execute_truth(metric:str,grain:str="aircraft",filters:dict[str,str|int]|None=None,limit:int=1000)->dict:
    """Execute approved synthetic metric with validated parameters."""
    return engine.semantic(metric,grain,filters,limit)

@mcp.tool()
def downstream_impact(job_id:str,max_nodes:int=1000)->dict:
    """Bounded traversal of fictional dependencies."""
    return engine.impact(job_id,max_nodes)

@mcp.tool()
def certification_demand()->list[dict]:
    """Counts of open jobs and available mechanics, not a capacity forecast."""
    return engine.certification()

app=mcp.streamable_http_app()

if __name__=="__main__":
    mcp.run(transport="stdio")
