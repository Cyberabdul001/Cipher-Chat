# backend/app/models/message.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean, Index, Enum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from app.db.database import Base

class MessageStatus(str, enum.Enum):
    sent = "sent"
    delivered = "delivered"
    read = "read"

class MessageType(str, enum.Enum):
    text = "text"
    image = "image"
    file = "file"
    voice = "voice"
    system = "system"

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chat_id = Column(UUID(as_uuid=True), ForeignKey("chats.id", ondelete="CASCADE"), nullable=False)
    sender_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    message_type = Column(Enum(MessageType), default=MessageType.text)
    content = Column(Text)  # Plain text (only on client side before encryption)
    encrypted_content = Column(Text)  # E2EE encrypted content
    file_url = Column(Text)  # URL for media/documents
    status = Column(Enum(MessageStatus), default=MessageStatus.sent)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    edited_at = Column(DateTime)
    deleted_at = Column(DateTime)
    expires_at = Column(DateTime)  # For disappearing messages
    is_deleted = Column(Boolean, default=False)
    
    __table_args__ = (
        Index("idx_messages_chat", "chat_id"),
        Index("idx_messages_sender", "sender_id"),
        Index("idx_messages_created", "created_at"),
    )

class MessageReceipt(Base):
    __tablename__ = "message_receipts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id = Column(UUID(as_uuid=True), ForeignKey("messages.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = Column(Enum(MessageStatus), default=MessageStatus.sent)
    read_at = Column(DateTime)
    delivered_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index("idx_message_receipts_message", "message_id"),
        Index("idx_message_receipts_user", "user_id"),
    )
