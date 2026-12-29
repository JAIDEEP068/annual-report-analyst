import asyncio, sys
import streamlit as st
from agent import ask, build_agent, sources

async def answer(question):
    agent = await build_agent()
    return await ask(agent, question)

def run(coro):
    # Windows needs the Proactor loop to start the MCP server process
    factory = asyncio.ProactorEventLoop if sys.platform == "win32" else None
    with asyncio.Runner(loop_factory=factory) as runner:
        return runner.run(coro)

st.title("Annual Report Analyst")
st.caption("Infosys and TCS, FY24 to FY26. Each question is answered on its own. "
           "Answers can be wrong, so check them against the report.")

question = st.chat_input("e.g. By what percent did TCS revenue grow in FY25?")
if question:
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Working..."):
                messages = run(answer(question))
        except Exception as e:
            st.error(f"{type(e).__name__}: {e}")
            st.stop()
        st.write(messages[-1].content)
        if found := sources(messages):
            st.caption("Pages searched: " + found)
        with st.expander("Tool calls"):
            for m in messages:
                for call in getattr(m, "tool_calls", []):
                    st.code(f"{call['name']} {call['args']}")
                if m.type == "tool":
                    st.text(str(m.content)[:500])
