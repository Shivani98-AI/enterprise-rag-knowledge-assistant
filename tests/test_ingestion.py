import pytest
from app.ingestion import chunk_text, extract_text

def test_chunk_text_returns_content():
    text = "alpha beta gamma " * 100
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    assert all(chunks)

def test_chunk_text_empty():
    assert chunk_text("   ") == []

def test_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("hello", chunk_size=10, overlap=10)

def test_txt_extraction():
    pages = extract_text("notes.txt", b"Company leave policy")
    assert pages == [(None, "Company leave policy")]

def test_rejects_unsupported_file():
    with pytest.raises(ValueError):
        extract_text("file.exe", b"not allowed")
