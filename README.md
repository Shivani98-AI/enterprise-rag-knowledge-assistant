# Enterprise AI Knowledge Assistant (Local RAG)

A zero-API-cost, local-first Retrieval-Augmented Generation (RAG) starter project.
It uses Ollama for local inference, Streamlit for the UI, PyMuPDF for PDF text
extraction, and SQLite for storing chunks and embeddings.

## Hardware profile

Designed as a lightweight learning/demo setup for an Apple Silicon Mac with 8 GB
unified memory. Start with the small `qwen2.5:1.5b` chat model and `all-minilm`
embedding model. Close memory-heavy applications while running the chat model.

## Architecture

1. Upload PDF/TXT/Markdown.
2. Extract text and split into overlapping chunks.
3. Create embeddings locally through Ollama `/api/embed`.
4. Store chunks and vectors in SQLite.
5. Embed the question and rank chunks with cosine similarity.
6. Send only retrieved excerpts to the local chat model.
7. Display the answer and source excerpts.

## 1. Install prerequisites

Install Ollama for macOS from https://ollama.com/download and move the app to
Applications. Open Ollama once. The official macOS instructions require macOS 14
Sonoma or newer and support Apple M-series chips.

Check the CLI:

```bash
ollama --version
```

If you use Homebrew instead, you can install with:

```bash
brew install ollama
```

Open Ollama or start the server in a separate Terminal window:

```bash
ollama serve
```

If the Ollama app is already running, the server may already be active. If you see
an "address already in use" message, do not start a second server; continue.

## 2. Download the free local models

In another Terminal window:

```bash
ollama pull qwen2.5:1.5b
ollama pull all-minilm
ollama list
```

- `qwen2.5:1.5b` is the small local chat model (about 986 MB in the Ollama library).
- `all-minilm` is the embedding-only model (about 46 MB).

Model files are downloaded once and run locally. The Ollama API used by the app
is `http://localhost:11434`. No API key is needed.

## 3. Create the Python environment

Check Python:

```bash
python3 --version
```

Use Python 3.11 or 3.12 if available. Then:

```bash
cd enterprise-rag-knowledge-assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If your Mac does not have Python 3.11/3.12, install a current supported Python
release from https://www.python.org/downloads/macos/ or use Homebrew:

```bash
brew install python@3.12
```

## 4. Run the app

Make sure Ollama is running and both models appear in `ollama list`.

From the project root:

```bash
streamlit run streamlit_app.py
```

Streamlit will print a local URL, usually http://localhost:8501.

## 5. Use it

1. Open the local Streamlit URL.
2. Upload a text-based PDF, TXT or Markdown document.
3. Click **Index uploaded documents**.
4. Open **Ask questions**.
5. Ask questions whose answers are contained in the document.
6. Expand **Retrieved evidence** to inspect the source chunks.

Try the included sample file `sample_data/company_handbook.txt`.

## 6. Run tests

```bash
python -m pytest -q
```

The tests cover text chunking, basic extraction, SQLite storage and vector ranking.
They do not test the quality of the local LLM; run the manual checks below too.

## 7. Manual acceptance tests

Use `sample_data/company_handbook.txt`:

- Ask: "How many annual leave days are provided?" Expected: 20 days, with a source.
- Ask: "How many sick leave days are provided?" Expected: 10 days, with a source.
- Ask: "What is the office Wi-Fi password?" Expected: the assistant says it cannot find this in the document.
- Upload the same file twice. The duplicate should be skipped.
- Delete the document from the sidebar and verify it disappears.
- Stop Ollama and try a question. The app should show a connection error, not silently claim success.

A successful test means the observed output matches the expected result. Do not claim
the app is production-ready based only on these starter tests.

## 8. Push to GitHub

Create an empty repository on GitHub named `enterprise-rag-knowledge-assistant`,
then run from the project directory:

```bash
git init
git add .
git commit -m "Build local RAG knowledge assistant"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/enterprise-rag-knowledge-assistant.git
git push -u origin main
```

Never commit `.env`, API keys, private business documents or the SQLite database.

## 9. Known limitations and production work

This is a portfolio MVP, not a production enterprise deployment.

Before using it with real client data, add:
- Authentication and role-based access control.
- Per-client data isolation and access checks.
- Encryption and secure backup/retention controls.
- Audit logging and deletion workflows.
- OCR for scanned PDFs.
- Better chunking, reranking and retrieval evaluation.
- Prompt-injection tests and stronger document trust boundaries.
- Rate limiting, resource limits and monitoring.
- A production database/vector store if the corpus grows.

The local models are small to fit the target hardware. They may make mistakes. Always
verify answers against the cited source documents.

## Application Demo

![Enterprise Knowledge Assistant](screenshots/Application%20demo%20screenshot.png)
