import asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            print([t.name for t in (await s.list_tools()).tools])
            for name, args in [
                ("query_financials", {"sql": "SELECT year, value FROM financials WHERE company='tcs' AND metric='revenue'"}),
                ("query_financials", {"sql": "DROP TABLE financials"}),
                ("search_reports", {"question": "Why did TCS release some associates in FY26?"}),
            ]:
                r = await s.call_tool(name, args)
                print("\n", name, "error" if r.isError else "ok")
                print(" ".join(c.text for c in r.content)[:400])

asyncio.run(main())
