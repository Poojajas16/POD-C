from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models import Conversation, ChatMessage
from app.nlp.simple_nlp import analyze_text

class ChatService:
    def __init__(self, db: Session):
        self.db = db

    def upsert_conversation(self, customer_number: str, window_minutes=30):
        cutoff = datetime.utcnow() - timedelta(minutes=window_minutes)
        convo = self.db.query(Conversation)\
            .filter(
                Conversation.customer_number == customer_number,
                Conversation.last_message_at > cutoff
            ).first()
        if not convo:
            convo = Conversation(customer_number=customer_number)
            self.db.add(convo)
            self.db.commit()
            self.db.refresh(convo)
        return convo

    def save_incoming(self, from_number: str, text: str):
        convo = self.upsert_conversation(from_number)
        nlp = analyze_text(text)
        msg = ChatMessage(
            conversation_id=convo.id,
            from_number=from_number,
            text=text,
            language=nlp["language"],
            intent=nlp["intent"]
        )
        self.db.add(msg)
        convo.last_message_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(msg)
        return msg

    def list_conversation(self, convo_id: int, limit=50):
        return self.db.query(ChatMessage)\
            .filter(ChatMessage.conversation_id == convo_id)\
            .order_by(ChatMessage.created_at.desc())\
            .limit(limit).all()
