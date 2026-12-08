from pathlib import Path
import re
import fitz

SUPPORTED = {".pdf", ".txt", ".md"}

def extract_text(filename: str, content: bytes) -> list[tuple[int | None, str]]:
    """Return (page_number, text) pairs. Page numbers are 1-based for PDFs."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError("Only PDF, TXT and Markdown files are supported.")
    if suffix == ".pdf":
        pages = []
        with fitz.open(stream=content, filetype="pdf") as pdf:
            for index, page in enumerate(pdf):
                text = page.get_text("text").strip()
                if text:
                    pages.append((index + 1, text))
        return pages
    text = content.decode("utf-8", errors="replace").strip()
    return [(None, text)] if text else []

def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    """Character-based chunking with overlap; keeps this starter lightweight."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0.")
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    chunks = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        if end < len(normalized):
            # Prefer ending at a word boundary.
            boundary = normalized.rfind(" ", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary
        piece = normalized[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(normalized):
            break
        start = max(end - overlap, start + 1)
    return chunks

def build_chunks(filename: str, content: bytes, chunk_size: int = 900, overlap: int = 120) -> list[dict]:
    result = []

    for page_number, text in extract_text(filename, content):
        sections = re.split(r"\n(?=[A-Z][A-Za-z ]{2,40}\n)", text)

        for section in sections:
            section = section.strip()
            if not section or len(section.split()) <= 5:
                continue

            for chunk in chunk_text(section, chunk_size, overlap):
                result.append({
                    "text": chunk,
                    "page": page_number
                })

    return result
