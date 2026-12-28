import re

from pypdf import PdfReader
from rank_bm25 import BM25Okapi


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def read_pdf(file, size=1000, overlap=200):
    chunks = []
    for page_no, page in enumerate(PdfReader(file).pages, start=1):
        text = (page.extract_text() or "").strip()
        for start in range(0, len(text), size - overlap):
            chunks.append({"page": page_no, "text": text[start:start + size]})
    return chunks


def search(chunks, question, k=4):
    docs = [tokenize(c["text"]) for c in chunks]
    words = set(tokenize(question))
    scores = BM25Okapi(docs).get_scores(list(words))
    matches = [i for i in range(len(chunks)) if words & set(docs[i])]
    if not matches:
        return chunks[:k]
    best = sorted(matches, key=lambda i: scores[i], reverse=True)[:k]
    return [chunks[i] for i in best]