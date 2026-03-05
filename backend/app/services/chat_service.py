# backend/app/services/chat_service.py
"""Service for chat operations"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from uuid import UUID
from typing import Optional, List

from app.models.chat import Chat, ChatParticipant, ChatType
from app.models.group import Group, GroupMember

class ChatService:
    
    @staticmethod
    async def create_private_chat(
        db: AsyncSession,
        user1_id: UUID,
        user2_id: UUID
    ) -> Chat:
        """Create a private chat between two users"""
        
        # Check if chat already exists
        existing = await db.execute(
            select(Chat).where(Chat.chat_type == ChatType.private)
        )
        existing_chats = existing.scalars().all()
        
        for chat in existing_chats:
            participants = await db.execute(
                select(ChatParticipant).where(
                    ChatParticipant.chat_id == chat.id
                )
            )
            participant_ids = [p.user_id for p in participants.scalars().all()]
            if set(participant_ids) == {user1_id, user2_id}:
                return chat
        
        # Create new private chat
        chat = Chat(chat_type=ChatType.private)
        db.add(chat)
        await db.flush()
        
        # Add participants
        for user_id in [user1_id, user2_id]:
            participant = ChatParticipant(
                chat_id=chat.id,
                user_id=user_id
            )
            db.add(participant)
        
        await db.flush()
        return chat
    
    @staticmethod
    async def create_group_chat(
        db: AsyncSession,
        group_id: UUID
    ) -> Chat:
        """Create a group chat"""
        chat = Chat(chat_type=ChatType.group, group_id=group_id)
        db.add(chat)
        await db.flush()
        return chat
    
    @staticmethod
    async def get_or_create_group_chat(
        db: AsyncSession,
        group_id: UUID
    ) -> Chat:
        """Get existing or create new group chat"""
        result = await db.execute(
            select(Chat).where(
                and_(
                    Chat.chat_type == ChatType.group,
                    Chat.group_id == group_id
                )
            )
        )
        chat = result.scalar_one_or_none()
        
        if not chat:
            chat = await ChatService.create_group_chat(db, group_id)
        
        return chat
    
    @staticmethod
    async def get_chat_participants(
        db: AsyncSession,
        chat_id: UUID
    ) -> List[UUID]:
        """Get all participant IDs for a chat"""
        result = await db.execute(
            select(ChatParticipant.user_id).where(
                ChatParticipant.chat_id == chat_id
            )
        )
        return [row[0] for row in result.all()]
    
    @staticmethod
    async def is_user_in_chat(
        db: AsyncSession,
        chat_id: UUID,
        user_id: UUID
    ) -> bool:
        """Check if user is a participant in chat"""
        result = await db.execute(
            select(ChatParticipant).where(
                and_(
                    ChatParticipant.chat_id == chat_id,
                    ChatParticipant.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none() is not None
