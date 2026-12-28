import re

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langchain_core.messages import AIMessage
from langchain.agents import create_agent

load_dotenv(override=True)


def stream_response_from_ai_agent(llm_id, query, allow_search, system_prompt, provider):
    llm = ChatGroq(model=llm_id) if provider == "Groq" else ChatOpenAI(model=llm_id)
    tools = [TavilySearch(max_results=2)] if allow_search else []
    agent = create_agent(model=llm, tools=tools, system_prompt=system_prompt)

    full, sent = "", 0
    for chunk, _ in agent.stream({"messages": query}, stream_mode="messages"):
        if not isinstance(chunk, AIMessage) or not isinstance(chunk.content, str):
            continue
        full += chunk.content
        if "<think>".startswith(full.strip()):
            continue
        visible = re.sub(r"<think>.*?(</think>|$)", "", full, flags=re.S).lstrip()
        if len(visible) > sent:
            yield visible[sent:]
            sent = len(visible)