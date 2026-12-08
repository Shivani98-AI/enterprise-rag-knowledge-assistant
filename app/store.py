import json
import math
import sqlite3
from pathlib import Path
from app.config import DB_PATH

def connect(db_path: str = DB_PATH):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: str = DB_PATH):
    with connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                sha256 TEXT NOT NULL UNIQUE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL,
                chunk_index INTEGER NOT NULL,
                page_number INTEGER,
                text TEXT NOT NULL,
                embedding TEXT NOT NULL,
                FOREIGN KEY(document_id) REFERENCES documents(id)
            )
        """)

def add_document(filename, sha256, chunks, db_path: str = DB_PATH):
    with connect(db_path) as conn:
        existing = conn.execute("SELECT id FROM documents WHERE sha256=?", (sha256,)).fetchone()
        if existing:
            return False, int(existing["id"])
        cursor = conn.execute(
            "INSERT INTO documents(filename, sha256) VALUES (?, ?)", (filename, sha256)
        )
        doc_id = cursor.lastrowid
        conn.executemany(
            """INSERT INTO chunks(document_id, chunk_index, page_number, text, embedding)
               VALUES (?, ?, ?, ?, ?)""",
            [
                (doc_id, i, item["page"], item["text"], json.dumps(item["embedding"]))
                for i, item in enumerate(chunks)
            ],
        )
        return True, int(doc_id)

def list_documents(db_path: str = DB_PATH):
    with connect(db_path) as conn:
        return [dict(row) for row in conn.execute(
            "SELECT id, filename, created_at FROM documents ORDER BY id DESC"
        ).fetchall()]

def delete_document(document_id: int, db_path: str = DB_PATH):
    with connect(db_path) as conn:
        conn.execute("DELETE FROM chunks WHERE document_id=?", (document_id,))
        conn.execute("DELETE FROM documents WHERE id=?", (document_id,))

def cosine_similarity(a, b):
    if len(a) != len(b) or not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if not norm_a or not norm_b:
        return 0.0
    return dot / (norm_a * norm_b)

def search(query_vector, top_k=4, db_path: str = DB_PATH):
    with connect(db_path) as conn:
        rows = conn.execute("""
            SELECT c.id, c.text, c.page_number, d.filename, c.embedding
            FROM chunks c JOIN documents d ON d.id=c.document_id
        """).fetchall()
    ranked = []
    for row in rows:
        vector = json.loads(row["embedding"])
        score = cosine_similarity(query_vector, vector)
        ranked.append({
            "chunk_id": row["id"],
            "filename": row["filename"],
            "page": row["page_number"],
            "text": row["text"],
            "score": score,
        })
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked[:top_k]
