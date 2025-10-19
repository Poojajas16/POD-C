from sqlalchemy import Column, Integer, DateTime, ForeignKey
from pgvector.sqlalchemy import Vector
from app.models import Base
from datetime import datetime, timezone

class MessageEmbedding(Base):
    __tablename__ = "message_embeddings"

    id = Column(Integer, primary_key=True)
    message_id = Column(Integer, ForeignKey("chat_messages.id"))
    vector = Column(Vector(1024))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
