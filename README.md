# Agent Desk: AI Agent Chatbot

An AI agent chatbot built with LangChain, FastAPI and Streamlit.

![Agent Desk screenshot](screenshot.png)

## Features
- Web search using Tavily
- Streaming responses
- Chat memory with saved history
- Image understanding (Qwen vision model)
- PDF chat with BM25 retrieval and page references
- Choice of Groq or OpenAI models

## Architecture
Streamlit UI (`frontend.py`) → FastAPI (`backend.py`) → LangChain agent (`ai_agent.py`)

PDF retrieval is in `rag.py`.

## Setup
Requires Python 3.10 and pipenv.

```bash
git clone https://github.com/shubham-bagde-1998/agentic-chatbot-fastapi.git
cd agentic-chatbot-fastapi
pipenv install
```

Create a `.env` file:

```
GROQ_API_KEY=your_key
TAVILY_API_KEY=your_key
OPENAI_API_KEY=your_key   # optional
```

## Run
On Windows, double-click `run.bat`. Or use two terminals:

```bash
pipenv run python backend.py
pipenv run streamlit run frontend.py
```