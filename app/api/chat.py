from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.chat_service import ChatService
from app.models import Conversation

router = APIRouter(prefix="/chat", tags=["Chat"])

# -------------------------------
# Create/Save incoming message (already have)
# -------------------------------
@router.post("/incoming")
def incoming_message(from_number: str, text: str, db: Session = Depends(get_db)):
    service = ChatService(db)
    msg = service.save_incoming(from_number, text)
    return {"id": msg.id, "language": msg.language, "intent": msg.intent}


# -------------------------------
# NEW: List all conversations
# -------------------------------
@router.get("/conversations")
def list_conversations(db: Session = Depends(get_db)):
    return db.query(Conversation).order_by(Conversation.last_message_at.desc()).all()


# -------------------------------
# NEW: Get messages in a conversation
# -------------------------------
@router.get("/conversations/{cid}")
def get_messages(cid: int, db: Session = Depends(get_db)):
    service = ChatService(db)
    return service.list_conversation(cid)
