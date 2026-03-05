# backend/app/services/message_service.py
"""Service for handling message operations and whisper logic"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from uuid import UUID
from datetime import datetime, timedelta
from typing import List, Optional

from app.models.message import Message, MessageReceipt, MessageStatus, MessageType
from app.models.whisper import WhisperRecipient
from app.models.chat import Chat, ChatParticipant, ChatType
from app.schemas.message import MessageCreate, WhisperMessageCreate

class MessageService:
    
    @staticmethod
    async def create_message(
        db: AsyncSession,
        sender_id: UUID,
        message_data: MessageCreate
    ) -> Message:
        """Create a regular message"""
        expires_at = None
        if message_data.expires_in_seconds:
            expires_at = datetime.utcnow() + timedelta(seconds=message_data.expires_in_seconds)
        
        message = Message(
            chat_id=message_data.chat_id,
            sender_id=sender_id,
            message_type=message_data.message_type,
            encrypted_content=message_data.encrypted_content,
            file_url=message_data.file_url,
            expires_at=expires_at,
            status=MessageStatus.sent
        )
        db.add(message)
        await db.flush()
        return message
    
    @staticmethod
    async def create_whisper_message(
        db: AsyncSession,
        sender_id: UUID,
        message_data: WhisperMessageCreate,
        group_member_ids: List[UUID]
    ) -> tuple[Message, List[WhisperRecipient]]:
        """
        Create a whisper message in a group.
        
        A whisper message is visible only to selected recipients in a group.
        
        Args:
            db: Database session
            sender_id: ID of the message sender
            message_data: Message creation data with whisper_recipient_ids
            group_member_ids: All members of the group (for validation)
        
        Returns:
            Tuple of (created message, list of whisper recipient records)
        
        Validation:
            - All whisper_recipient_ids must be group members
            - Cannot send whisper to self
            - At least 1 recipient required
        """
        
        # Validate that all whisper recipients are group members
        whisper_recipient_set = set(message_data.whisper_recipient_ids)
        group_member_set = set(group_member_ids)
        
        # Check if all whisper recipients are in the group
        invalid_recipients = whisper_recipient_set - group_member_set
        if invalid_recipients:
            raise ValueError(f"Invalid recipients (not group members): {invalid_recipients}")
        
        # Cannot whisper to self
        if sender_id in whisper_recipient_set:
            whisper_recipient_set.remove(sender_id)
        
        if not whisper_recipient_set:
            raise ValueError("Must have at least one valid whisper recipient")
        
        # Create the message (marked for group but visible only to whisper recipients)
        expires_at = None
        if message_data.expires_in_seconds:
            expires_at = datetime.utcnow() + timedelta(seconds=message_data.expires_in_seconds)
        
        message = Message(
            chat_id=message_data.chat_id,
            sender_id=sender_id,
            message_type=message_data.message_type,
            encrypted_content=message_data.encrypted_content,
            file_url=message_data.file_url,
            expires_at=expires_at,
            status=MessageStatus.sent
        )
        db.add(message)
        await db.flush()  # Get the message ID
        
        # Create whisper recipient entries for each selected user
        whisper_recipients = []
        for recipient_id in whisper_recipient_set:
            whisper_recipient = WhisperRecipient(
                message_id=message.id,
                recipient_user_id=recipient_id,
                status=MessageStatus.sent
            )
            db.add(whisper_recipient)
            whisper_recipients.append(whisper_recipient)
        
        await db.flush()
        return message, whisper_recipients
    
    @staticmethod
    async def get_whisper_recipients_for_message(
        db: AsyncSession,
        message_id: UUID
    ) -> List[UUID]:
        """Get all recipient IDs for a whisper message"""
        result = await db.execute(
            select(WhisperRecipient.recipient_user_id).where(
                WhisperRecipient.message_id == message_id
            )
        )
        return [row[0] for row in result.all()]
    
    @staticmethod
    async def update_message_status(
        db: AsyncSession,
        message_id: UUID,
        user_id: UUID,
        new_status: MessageStatus
    ) -> Optional[MessageReceipt]:
        """Update read receipt status for a message"""
        receipt = await db.execute(
            select(MessageReceipt).where(
                and_(
                    MessageReceipt.message_id == message_id,
                    MessageReceipt.user_id == user_id
                )
            )
        )
        receipt_obj = receipt.scalar_one_or_none()
        
        if receipt_obj:
            receipt_obj.status = new_status
            if new_status == MessageStatus.delivered:
                receipt_obj.delivered_at = datetime.utcnow()
            elif new_status == MessageStatus.read:
                receipt_obj.read_at = datetime.utcnow()
            await db.flush()
        
        return receipt_obj
    
    @staticmethod
    async def get_chat_messages(
        db: AsyncSession,
        chat_id: UUID,
        user_id: UUID,
        limit: int = 50
    ) -> List[Message]:
        """
        Get messages for a chat.
        
        For whisper messages, only include if the user is a whisper recipient.
        """
        # Get regular messages (non-whisper) and filter whisper messages
        result = await db.execute(
            select(Message)
            .where(Message.chat_id == chat_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        
        messages = result.scalars().all()
        filtered_messages = []
        
        for msg in messages:
            # Check if this is a whisper message by checking whisper_recipients
            whisper_check = await db.execute(
                select(WhisperRecipient).where(
                    WhisperRecipient.message_id == msg.id
                ).limit(1)
            )
            
            has_whisper_recipients = whisper_check.scalar_one_or_none() is not None
            
            if has_whisper_recipients:
                # Check if user is a whisper recipient
                recipient_check = await db.execute(
                    select(WhisperRecipient).where(
                        and_(
                            WhisperRecipient.message_id == msg.id,
                            WhisperRecipient.recipient_user_id == user_id
                        )
                    )
                )
                if recipient_check.scalar_one_or_none():
                    filtered_messages.append(msg)
            else:
                # Regular message, include for all chat members
                filtered_messages.append(msg)
        
        return filtered_messages[:limit]
    
    @staticmethod
    async def delete_message(
        db: AsyncSession,
        message_id: UUID,
        user_id: UUID
    ) -> bool:
        """Soft delete a message (only sender can delete)"""
        message = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        msg = message.scalar_one_or_none()
        
        if not msg or msg.sender_id != user_id:
            return False
        
        msg.is_deleted = True
        msg.deleted_at = datetime.utcnow()
        await db.flush()
        return True
