# backend/app/models/status.py
from sqlalchemy import Column, String, DateTime, ForeignKey, Index, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timedelta
import uuid
from app.db.database import Base

class StatusUpdate(Base):
    __tablename__ = "status_updates"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content_url = Column(Text, nullable=False)
    content_type = Column(String(20))  # 'text' or 'image'
    text_content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, default=lambda: datetime.utcnow() + timedelta(hours=24))
    
    __table_args__ = (
        Index("idx_status_updates_user", "user_id"),
        Index("idx_status_updates_expires", "expires_at"),
    )

class StatusViewer(Base):
    __tablename__ = "status_viewers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status_id = Column(UUID(as_uuid=True), ForeignKey("status_updates.id", ondelete="CASCADE"), nullable=False)
    viewer_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    viewed_at = Column(DateTime, default=datetime.utcnow)
