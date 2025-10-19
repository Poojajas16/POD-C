from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from datetime import datetime, timezone
from .database import Base
from sqlalchemy.orm import relationship




# -------------------------
# Existing Message Model
# -------------------------
class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    sender = Column(String)  # 'user' or 'bot'
    text = Column(String)    # ✅ this must exist!
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")


# -------------------------
# Bulk Job Model
# -------------------------
class BulkJob(Base):
    __tablename__ = "bulk_jobs"

    id = Column(Integer, primary_key=True)
    template = Column(String, nullable=False)
    # Use timezone-aware datetime instead of deprecated utcnow
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    status = Column(String, default="queued")  # queued, running, done, failed


# -------------------------
# Bulk Message Model
# -------------------------
class BulkMessage(Base):
    __tablename__ = "bulk_messages"

    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey("bulk_jobs.id"))
    to_number = Column(String, index=True)
    status = Column(String, default="pending")  # pending, sent, failed
    attempts = Column(Integer, default=0)
    last_error = Column(String)
    payload = Column(JSON)


# -------------------------
# Conversation Model
# -------------------------
class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True)
    customer_number = Column(String, index=True)
    last_message_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


# -------------------------
# Chat Message Model
# -------------------------
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    from_number = Column(String)
    text = Column(Text)
    language = Column(String, default="unknown")
    intent = Column(String, default="unclassified")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))




