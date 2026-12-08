import hashlib
from app.config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K
from app.ingestion import build_chunks
from app.ollama_client import embed_texts, chat
from app.store import add_document, search

def ingest_file(filename: str, content: bytes):
    digest = hashlib.sha256(content).hexdigest()
    raw_chunks = build_chunks(filename, content, CHUNK_SIZE, CHUNK_OVERLAP)
    if not raw_chunks:
        raise ValueError("No readable text found. Scanned PDFs need OCR before ingestion.")
    vectors = embed_texts([item["text"] for item in raw_chunks])
    for item, vector in zip(raw_chunks, vectors):
        item["embedding"] = vector
    return add_document(filename, digest, raw_chunks)

def answer_question(question: str, top_k: int = TOP_K):
    question = question.strip()
    if not question:
        raise ValueError("Enter a question.")
    query_vector = embed_texts([question])[0]
    results = search(query_vector, top_k=top_k)
    if not results:
        return "No documents have been indexed yet.", []
    # A small threshold helps avoid presenting unrelated chunks as evidence.
    relevant = [r for r in results if r["score"] >= 0.20]
    if not relevant:
        return "I couldn't find that in the uploaded documents.", results
    excerpts = []
    for index, item in enumerate(relevant, start=1):
        page = f", page {item['page']}" if item["page"] else ""
        excerpts.append(
            f"[S{index}] Source: {item['filename']}{page}\n"
            f"Relevance score: {item['score']:.3f}\n"
            f"Excerpt: {item['text']}"
        )
    prompt = (
        "Answer the question using only these retrieved excerpts. "
        "If they do not support an answer, say you cannot find it. "
        "Cite claims with [S1], [S2], etc.\n\n"
        f"QUESTION:\n{question}\n\nEXCERPTS:\n" + "\n\n".join(excerpts)
    )
    return chat(prompt), relevant
