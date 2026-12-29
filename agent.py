import asyncio, json, sys
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama

SYSTEM = """You answer questions about Infosys and TCS annual reports, fy24 to fy26.

Pick one route:
- Why, what drove, what supported, or what items: call search_reports.
- A figure: call get_financials.
- A calculation: call get_financials, then calculate.

Never describe what you are about to do. Call the tool directly. Write text only as the final answer.
Revenue per employee in lakh = revenue * 100 / headcount.
If the question is about another year, a forecast, or something the reports don't state, reply exactly: not found
Never guess or predict."""

current = {}

async def build_agent():
    client = MultiServerMCPClient({"reports": {
        "command": sys.executable, "args": ["mcp_server.py"], "transport": "stdio"}})
    tools = await client.get_tools()
    mcp_search = next(t for t in tools if t.name == "search_reports")

    @tool
    async def search_reports():
        """Search the annual report text for the user's current question."""
        return await mcp_search.ainvoke({"question": current["q"]})

    tools = [search_reports if t.name == "search_reports" else t for t in tools]
    llm = ChatOllama(model="qwen2.5:7b", temperature=0, num_ctx=8192)
    return create_agent(llm, tools, system_prompt=SYSTEM)

def sources(messages):
    """File and page of every chunk the search tool returned."""
    pages = set()
    for m in messages:
        if m.type == "tool" and m.name == "search_reports":
            blocks = m.content
            if isinstance(blocks, str):
                blocks = json.loads(blocks) if blocks.startswith("[") else []
            for block in blocks:
                try:
                    d = json.loads(block["text"])
                    pages.add((d["file"], d["page"]))
                except (ValueError, KeyError, TypeError):
                    pass
    return ", ".join(f"{f} p{p}" for f, p in sorted(pages))

async def ask(agent, question):
    current["q"] = question
    result = await agent.ainvoke(
        {"messages": [("user", question)]}, {"recursion_limit": 20})
    return result["messages"]

async def main():
    agent = await build_agent()
    while question := input("\nQuestion: ").strip():
        try:
            messages = await ask(agent, question)
        except Exception as e:
            print("stopped:", type(e).__name__, e)
            continue
        for m in messages:
            for call in getattr(m, "tool_calls", []):
                print("  ->", call["name"], call["args"])
        print(messages[-1].content)
        if found := sources(messages):
            print("Retrieved from:", found)

if __name__ == "__main__":
    asyncio.run(main())
