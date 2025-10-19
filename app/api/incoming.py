from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.chat_service import ChatService  # ✅ handles conversation logic

router = APIRouter()

@router.post("/incoming")
def handle_incoming_message(
    from_number: str = Query(...),
    text: str = Query(...),
    db: Session = Depends(get_db),
):
    """
    Simulate incoming WhatsApp message → detect intent + reply
    """

    chat_service = ChatService(db)

    # Detect language (simple demo)
    language = "en"

    # Very basic intent detection (can later use NLP or Cohere)
    text_lower = text.lower()
    if "price" in text_lower:
        intent = "pricing_query"
    elif "buy" in text_lower or "purchase" in text_lower:
        intent = "purchase_intent"
    elif "hi" in text_lower or "hello" in text_lower:
        intent = "greeting"
    else:
        intent = "unknown"

    # Save message & conversation
    convo, message = chat_service.save_incoming_message(from_number, text)

    return {
        "id": message.id,
        "language": language,
        "intent": intent,
        "conversation_id": convo.id,
    }
