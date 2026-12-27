from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func

from app.database import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    match_id = Column(String(50), default="demo", nullable=False)
    message = Column(Text, nullable=False)
    moderation_status = Column(String(20), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())