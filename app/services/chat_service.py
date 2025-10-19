from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models import Conversation, Message


class ChatService:
    def __init__(self, db: Session):
        self.db = db

    def save_incoming_message(self, from_number: str, text: str):
        """
        Save incoming WhatsApp message and link it to an active conversation.
        Creates a new conversation if the last one was more than 30 mins ago.
        """
        # ⏱ Define cutoff time (30 mins ago, using timezone-aware UTC)
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)

        # 🔍 Try to find an active conversation for this customer
        convo = (
            self.db.query(Conversation)
            .filter(Conversation.customer_number == from_number)
            .filter(Conversation.last_message_at >= cutoff)
            .first()
        )

        # 🆕 Create a new conversation if none found or expired
        if not convo:
            convo = Conversation(
                customer_number=from_number,
                last_message_at=datetime.now(timezone.utc)
            )
            self.db.add(convo)
            self.db.commit()
            self.db.refresh(convo)

        # 💬 Save the incoming message
        msg = Message(
            conversation_id=convo.id,
            text=text,
            sender="user",
            created_at=datetime.now(timezone.utc)
        )
        self.db.add(msg)

        # 🔄 Update conversation timestamp
        convo.last_message_at = datetime.now(timezone.utc)

        # 💾 Commit changes
        self.db.commit()
        self.db.refresh(msg)

        return convo, msg

    # ✅ Compatibility alias for old tests
    def save_incoming(self, from_number: str, text: str):
        """Alias for backward compatibility with unit tests."""
        return self.save_incoming_message(from_number, text)


