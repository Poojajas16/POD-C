from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.summary_service import SummaryService

router = APIRouter()

@router.get("/summarize/{convo_id}")
def summarize_conversation(convo_id: int, db: Session = Depends(get_db)):
    service = SummaryService(db)
    summary = service.summarize_conversation(convo_id)
    return {"conversation_id": convo_id, "summary": summary}