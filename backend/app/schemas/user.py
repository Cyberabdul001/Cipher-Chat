# backend/app/schemas/user.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from uuid import UUID

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None
    e2ee_public_key: str  # RSA public key (PEM format)
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "password": "securepass123",
                "full_name": "John Doe",
                "e2ee_public_key": "-----BEGIN PUBLIC KEY-----\n..."
            }
        }

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    profile_picture_url: Optional[str] = None
    phone_number: Optional[str] = None

class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    full_name: Optional[str]
    profile_picture_url: Optional[str]
    bio: Optional[str]
    phone_number: Optional[str]
    last_seen: datetime
    is_online: bool
    e2ee_public_key: str
    created_at: datetime
    
    class Config:
        from_attributes = True
