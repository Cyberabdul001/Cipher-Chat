# backend/app/schemas/group.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class GroupCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    member_ids: Optional[List[UUID]] = None

class GroupResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    creator_id: Optional[UUID]
    group_picture_url: Optional[str]
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class GroupMemberResponse(BaseModel):
    id: UUID
    user_id: UUID
    group_id: UUID
    role: str
    joined_at: datetime
    
    class Config:
        from_attributes = True
