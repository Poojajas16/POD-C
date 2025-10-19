# 7 — API Endpoints (app/api/vector.py)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Message # ✅ Make sure this is imported
from app.services.embedding_service import EmbeddingService
from app.services.summary_service import SummaryService

router = APIRouter()

# --- Dependency for DB session ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 1️⃣ Embed and store message ---
@router.post("/embed-message")
def embed_message(message_id: int, db: Session = Depends(get_db)):
    svc = EmbeddingService(db)
    msg = db.get(Message, message_id)


    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")

    vec = svc.embed_text(msg.content)  # ✅ Uses Cohere embedding under the hood
    emb = svc.store_embedding(message_id, vec)
    return {
    "id": emb.id,
    "message_id": emb.message_id,
    "embedding_length": len(emb.vector)
}

# --- 2️⃣ Find similar messages ---
@router.get("/similar")
def similar_messages(text: str, db: Session = Depends(get_db)):
    svc = EmbeddingService(db)
    vec = svc.embed_text(text)
    rows = svc.search_similar(vec)
    return [
        {"message_id": r[0], "distance": r[1]}
        for r in rows
    ]

# --- 3️⃣ Summarize conversation ---
@router.get("/summarize/{cid}")
def summarize(cid: int, db: Session = Depends(get_db)):
    svc = SummaryService(db)
    summary = svc.summarize_conversation(cid)
    return {"summary": summary}
