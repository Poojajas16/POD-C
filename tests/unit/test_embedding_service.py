from app.services.embedding_service import EmbeddingService

def test_embed_text_returns_vector(mocker, db_session):
    # ✅ Match real Cohere API structure
    fake = {"embeddings": [[0.1, 0.2] * 768]}

    mock_response = mocker.Mock()
    mock_response.json.return_value = fake
    mock_response.raise_for_status = lambda: None
    mock_response.status_code = 200
    mock_response.text = "OK"

    mocker.patch("app.services.embedding_service.requests.post", return_value=mock_response)

    vec = EmbeddingService(db_session).embed_text("hello")

    assert isinstance(vec, list)
    assert len(vec) == 1536  # because [0.1, 0.2] * 768 gives 1536 elements
