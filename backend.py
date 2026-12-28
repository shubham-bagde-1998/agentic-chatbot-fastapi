from typing import List

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from ai_agent import stream_response_from_ai_agent


class RequestState(BaseModel):
    model_name: str
    model_provider: str
    system_prompt: str
    messages: List[dict]
    allow_search: bool


ALLOWED_MODEL_NAMES = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "gpt-4o-mini",
]

app = FastAPI(title="LangGraph AI Agent")


@app.post("/chat/stream")
def chat_stream(request: RequestState):
    def generate():
        if request.model_name not in ALLOWED_MODEL_NAMES:
            yield "Error: Invalid model name"
            return
        try:
            yield from stream_response_from_ai_agent(
                request.model_name, request.messages, request.allow_search,
                request.system_prompt, request.model_provider,
            )
        except Exception as e:
            yield f"Error: {e}"

    return StreamingResponse(generate(), media_type="text/plain; charset=utf-8")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9999)