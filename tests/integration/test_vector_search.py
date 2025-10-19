from app.services.embedding_service import EmbeddingService

def test_search_similar_returns_rows(db_session, mocker):
    svc = EmbeddingService(db_session)

    
    vec = [0.1] * 1024


    # ✅ Store embedding
    svc.store_embedding(1, vec)

    # ✅ Run similarity search
    rows = svc.search_similar(vec)

    # ✅ Verify results
    assert len(rows) > 0
    assert rows[0][0] == 1  # message_id should match
    assert "distance" in rows[0]._mapping or len(rows[0]) == 2
