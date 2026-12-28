import base64
import json
from pathlib import Path

import requests
import streamlit as st

from rag import read_pdf, search

API_URL = "http://127.0.0.1:9999/chat/stream"
HISTORY_FILE = Path("chat_history.json")
PDF_FILE = Path("pdf_data.json")
VISION_MODEL = "qwen/qwen3.8-27b"
MODELS = {
    "Groq": ["openai/gpt-oss-120b", "openai/gpt-oss-20b"],
    "OpenAI": ["gpt-4o-mini"],
}


def load(path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def save(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def show(msg):
    if msg.get("image"):
        st.image(msg["image"], width=300)
    st.markdown(msg["text"])
    if msg.get("pages"):
        st.caption("PDF ke pages jo padhe gaye: " + msg["pages"])


st.set_page_config(page_title="Agent Desk", page_icon="logo.svg", layout="centered")

if "history" not in st.session_state:
    st.session_state.history = load(HISTORY_FILE, [])
if "pdf" not in st.session_state:
    st.session_state.pdf = load(PDF_FILE, None)

with st.sidebar:
    st.header("Agent settings")
    provider = st.radio("Provider", list(MODELS), horizontal=True)
    model = st.selectbox("Model", MODELS[provider])
    allow_search = st.toggle("Web search", value=True)
    system_prompt = st.text_area(
        "Instructions for the agent",
        value="You are a smart and friendly assistant. Always reply in the same "
              "language and script the user uses.",
        height=140,
    )
    pdf_status = st.empty()
    if st.button("Clear chat", use_container_width=True):
        st.session_state.history = []
        st.session_state.pdf = None
        HISTORY_FILE.unlink(missing_ok=True)
        PDF_FILE.unlink(missing_ok=True)
        st.rerun()

col1, col2 = st.columns([1, 7], vertical_alignment="center")
col1.image("logo.svg", width=72)
col2.title("Agent Desk")

entry = st.chat_input(
    "Ask your agent anything",
    accept_file=True,
    file_type=["png", "jpg", "jpeg", "webp", "pdf"],
)
query, image = None, None
if entry:
    query = entry.text
    if entry.files:
        file = entry.files[0]
        if file.type == "application/pdf":
            chunks = read_pdf(file)
            if chunks:
                st.session_state.pdf = {"name": file.name, "chunks": chunks}
                save(PDF_FILE, st.session_state.pdf)
                query = query or "Is PDF ka summary do"
            else:
                st.error("Is PDF mein text nahi mila. Shayad ye scanned hai.")
                query = None
        else:
            data64 = base64.b64encode(file.getvalue()).decode()
            image = f"data:{file.type};base64,{data64}"
            query = query or "Is image ko samjhao"

if st.session_state.pdf:
    pdf_status.success("PDF: " + st.session_state.pdf["name"])

if not st.session_state.history and not query:
    st.subheader("What can I help you with?")
    for example in [
        "What are the latest trends in AI?",
        "Explain RAG in simple words",
        "Plan my study schedule for FastAPI",
    ]:
        if st.button(example, use_container_width=True):
            query = example

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        show(msg)

if query:
    user_msg = {"role": "user", "text": query, "image": image}
    st.session_state.history.append(user_msg)
    with st.chat_message("user"):
        show(user_msg)

    recent = st.session_state.history[-10:]
    texts = [m["text"] for m in recent]

    pages = ""
    if st.session_state.pdf:
        found = search(st.session_state.pdf["chunks"], query)
        context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in found)
        pages = ", ".join(str(p) for p in sorted({c["page"] for c in found}))
        texts[-1] = (
            "Use this PDF content if the question is about the PDF. "
            "If the answer is not in it, say so.\n\n"
            f"{context}\n\nQuestion: {query}"
        )

    with_image = [i for i, m in enumerate(recent) if m.get("image")]
    last_image = with_image[-1] if with_image else None

    messages = []
    for i, m in enumerate(recent):
        content = texts[i]
        if i == last_image:
            content = [
                {"type": "text", "text": texts[i]},
                {"type": "image_url", "image_url": {"url": m["image"]}},
            ]
        messages.append({"role": m["role"], "content": content})

    use_model = model
    if last_image is not None and provider == "Groq":
        use_model = VISION_MODEL

    payload = {
        "model_name": use_model,
        "model_provider": provider,
        "system_prompt": system_prompt,
        "messages": messages,
        "allow_search": allow_search,
    }

    with st.chat_message("assistant"):
        try:
            res = requests.post(API_URL, json=payload, stream=True, timeout=120)
            res.raise_for_status()
            res.encoding = "utf-8"
            answer = st.write_stream(
                res.iter_content(chunk_size=None, decode_unicode=True)
            )
            if answer and not answer.startswith("Error:"):
                if pages:
                    st.caption("PDF ke pages jo padhe gaye: " + pages)
                st.session_state.history.append(
                    {"role": "assistant", "text": answer, "pages": pages}
                )
                save(HISTORY_FILE, st.session_state.history)
        except requests.RequestException as e:
            st.error(f"Backend error: {e}")