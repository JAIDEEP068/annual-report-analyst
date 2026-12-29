import gradio as gr
from agent import ask, build_agent, sources

async def reply(message, history):
    messages = await ask(await build_agent(), message)
    text = messages[-1].content
    if found := sources(messages):
        text += f"\n\nPages searched: {found}"
    return text

gr.ChatInterface(reply, title="Annual Report Analyst").launch()