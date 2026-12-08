import streamlit as st
from app.config import CHAT_MODEL, EMBED_MODEL
from app.ollama_client import check_model, OllamaError
from app.rag import ingest_file, answer_question
from app.store import init_db, list_documents, delete_document

st.set_page_config(page_title="Local Enterprise RAG Assistant", page_icon="📚", layout="wide")
init_db()

st.title("📚 Enterprise Knowledge Assistant")
st.caption("Private, local-first RAG demo · Documents stay on this computer")

with st.sidebar:
    st.subheader("Local model status")
    chat_ok = check_model(CHAT_MODEL)
    embed_ok = check_model(EMBED_MODEL)
    st.write(f"Chat model: {'✅' if chat_ok else '❌'} `{CHAT_MODEL}`")
    st.write(f"Embedding model: {'✅' if embed_ok else '❌'} `{EMBED_MODEL}`")
    st.caption("If a model is missing, run the setup commands in README.md.")
    st.divider()
    st.subheader("Indexed documents")
    docs = list_documents()
    if not docs:
        st.info("No documents indexed yet.")
    for doc in docs:
        left, right = st.columns([4, 1])
        left.caption(doc["filename"])
        if right.button("Delete", key=f"del_{doc['id']}"):
            delete_document(doc["id"])
            st.rerun()

if not (chat_ok and embed_ok):
    st.warning("Start Ollama and download both models before using the app.")
    st.code(f"ollama pull {CHAT_MODEL}\nollama pull {EMBED_MODEL}")
    st.stop()

upload_tab, ask_tab, about_tab = st.tabs(["1 · Upload documents", "2 · Ask questions", "About"])

with upload_tab:
    st.subheader("Add a knowledge source")
    files = st.file_uploader(
        "Upload PDF, TXT or Markdown files",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
    )
    if st.button("Index uploaded documents", type="primary", disabled=not files):
        for file in files:
            try:
                with st.spinner(f"Processing {file.name}..."):
                    inserted, doc_id = ingest_file(file.name, file.getvalue())
                if inserted:
                    st.success(f"Indexed {file.name} (document #{doc_id}).")
                else:
                    st.info(f"{file.name} is already indexed; skipped duplicate.")
            except Exception as exc:
                st.error(f"{file.name}: {exc}")
    st.caption("Text-based PDFs work directly. Scanned/image-only PDFs need OCR, which is a future extension.")

with ask_tab:
    st.subheader("Ask your documents")
    question = st.text_area("Question", placeholder="What is the company's leave policy?")
    top_k = st.slider("Retrieved excerpts", min_value=1, max_value=6, value=4)
    if st.button("Get answer", type="primary"):
        try:
            with st.spinner("Searching documents and generating an answer locally..."):
                answer, sources = answer_question(question, top_k=top_k)
            st.markdown("### Answer")
            st.write(answer)
            if sources:
                with st.expander("Retrieved evidence"):
                    for i, source in enumerate(sources, start=1):
                        page = f" · page {source['page']}" if source["page"] else ""
                        st.markdown(
                            f"**[S{i}] {source['filename']}{page}** · "
                            f"similarity {source['score']:.3f}"
                        )
                        st.write(source["text"])
        except (OllamaError, ValueError) as exc:
            st.error(str(exc))

with about_tab:
    st.markdown("""
    **What this demo does**
    - Extracts text from PDFs, TXT and Markdown.
    - Splits text into overlapping chunks.
    - Creates local embeddings with Ollama.
    - Stores text and vectors in SQLite.
    - Retrieves similar chunks with cosine similarity.
    - Generates a grounded answer using a local LLM.

    **Current limitations**
    - Scanned PDFs require OCR.
    - Retrieval is a lightweight baseline, not a production-grade vector database.
    - Small local models can miss nuance or generate unsupported statements.
    - This demo has no login, multi-tenant isolation, encryption-at-rest policy,
      audit trail or production backup strategy.
    """)
