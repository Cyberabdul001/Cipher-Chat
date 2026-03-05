# backend/app/models/call.py
from sqlalchemy import Column, String, DateTime, ForeignKey, Index, Integer
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.db.database import Base

class CallHistory(Base):
    __tablename__ = "call_history"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    caller_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    callee_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    group_id = Column(UUID(as_uuid=True), ForeignKey("groups.id", ondelete="SET NULL"))
    call_duration = Column(Integer)  # Duration in seconds
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime)
    call_status = Column(String(50), default="active")  # 'active', 'completed', 'missed', 'rejected'
    
    __table_args__ = (
        Index("idx_call_history_caller", "caller_id"),
        Index("idx_call_history_callee", "callee_id"),
    )
