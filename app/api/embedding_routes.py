from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.embedding_service import EmbeddingService

router = APIRouter()

@router.post("/embed-text")
def embed_text_route(text: str, db: Session = Depends(get_db)):
    """
    Generate an embedding using Cohere and store it in the database.
    """
    service = EmbeddingService(db)
    vector = service.embed_text(text)
    return {
        "embedding_length": len(vector),
        "embedding_preview": vector[:10]  # show only first 10 numbers
    }
