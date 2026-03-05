# backend/app/schemas/chat.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class ChatCreate(BaseModel):
    chat_type: str  # 'private', 'group'
    participant_ids: Optional[List[UUID]] = None
    group_id: Optional[UUID] = None

class ChatResponse(BaseModel):
    id: UUID
    chat_type: str
    group_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
