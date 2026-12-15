"""Actual SDK client for local or hosted synthetic Streamable HTTP MCP."""
import argparse
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def main(url):
    async with streamablehttp_client(url) as (read,write,_):
        async with ClientSession(read,write) as session:
            await session.initialize()
            print([t.name for t in (await session.list_tools()).tools])
            result=await session.call_tool("execute_truth",{"metric":"labor.rework.actual_hours","grain":"aircraft","limit":12})
            if result.isError:raise RuntimeError("MCP operation failed")
            print(result.model_dump_json(indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--url",default="http://127.0.0.1:8001/mcp")
    asyncio.run(main(p.parse_args().url))
