# backend/app/schemas/message.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class MessageCreate(BaseModel):
    chat_id: UUID
    encrypted_content: str  # Base64 encoded encrypted message
    message_type: str = "text"  # 'text', 'image', 'file', 'voice'
    file_url: Optional[str] = None
    expires_in_seconds: Optional[int] = None  # For disappearing messages
    
    class Config:
        json_schema_extra = {
            "example": {
                "chat_id": "123e4567-e89b-12d3-a456-426614174000",
                "encrypted_content": "base64encodedencryptedtext",
                "message_type": "text"
            }
        }

class WhisperMessageCreate(BaseModel):
    """Schema for creating a whisper message in a group"""
    chat_id: UUID
    group_id: UUID
    encrypted_content: str  # Encrypted message
    whisper_recipient_ids: List[UUID] = Field(..., min_length=1, max_length=100)
    message_type: str = "text"
    file_url: Optional[str] = None
    expires_in_seconds: Optional[int] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "chat_id": "123e4567-e89b-12d3-a456-426614174000",
                "group_id": "223e4567-e89b-12d3-a456-426614174001",
                "encrypted_content": "base64encodedencryptedtext",
                "whisper_recipient_ids": [
                    "323e4567-e89b-12d3-a456-426614174002",
                    "423e4567-e89b-12d3-a456-426614174003"
                ]
            }
        }

class MessageResponse(BaseModel):
    id: UUID
    chat_id: UUID
    sender_id: Optional[UUID]
    message_type: str
    encrypted_content: str
    file_url: Optional[str]
    status: str
    created_at: datetime
    expires_at: Optional[datetime]
    is_deleted: bool
    
    class Config:
        from_attributes = True

class MessageReceiptResponse(BaseModel):
    message_id: UUID
    user_id: UUID
    status: str
    read_at: Optional[datetime]
    delivered_at: Optional[datetime]
    
    class Config:
        from_attributes = True
