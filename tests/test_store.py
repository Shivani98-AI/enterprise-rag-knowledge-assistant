from app.store import init_db, add_document, search, delete_document, list_documents

def test_store_and_search(tmp_path):
    db = str(tmp_path / "test.sqlite3")
    init_db(db)
    chunks = [{"text": "leave policy says 20 days", "page": 1, "embedding": [1.0, 0.0]}]
    inserted, doc_id = add_document("policy.txt", "abc123", chunks, db)
    assert inserted is True
    results = search([1.0, 0.0], top_k=1, db_path=db)
    assert results[0]["filename"] == "policy.txt"
    assert results[0]["score"] == 1.0
    delete_document(doc_id, db)
    assert list_documents(db) == []
