# backend/app/services/group_service.py
"""Service for group operations"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from uuid import UUID
from typing import List, Optional

from app.models.group import Group, GroupMember

class GroupService:
    
    @staticmethod
    async def create_group(
        db: AsyncSession,
        name: str,
        creator_id: UUID,
        description: Optional[str] = None,
        member_ids: Optional[List[UUID]] = None
    ) -> Group:
        """Create a new group"""
        group = Group(
            name=name,
            creator_id=creator_id,
            description=description
        )
        db.add(group)
        await db.flush()
        
        # Add creator as admin
        creator_member = GroupMember(
            group_id=group.id,
            user_id=creator_id,
            role="admin"
        )
        db.add(creator_member)
        
        # Add other members
        if member_ids:
            for member_id in member_ids:
                if member_id != creator_id:
                    member = GroupMember(
                        group_id=group.id,
                        user_id=member_id,
                        role="member"
                    )
                    db.add(member)
        
        await db.flush()
        return group
    
    @staticmethod
    async def get_group_members(
        db: AsyncSession,
        group_id: UUID
    ) -> List[UUID]:
        """Get all member IDs for a group"""
        result = await db.execute(
            select(GroupMember.user_id).where(
                GroupMember.group_id == group_id
            )
        )
        return [row[0] for row in result.all()]
    
    @staticmethod
    async def is_user_group_member(
        db: AsyncSession,
        group_id: UUID,
        user_id: UUID
    ) -> bool:
        """Check if user is a member of the group"""
        result = await db.execute(
            select(GroupMember).where(
                and_(
                    GroupMember.group_id == group_id,
                    GroupMember.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none() is not None
    
    @staticmethod
    async def add_member_to_group(
        db: AsyncSession,
        group_id: UUID,
        user_id: UUID,
        role: str = "member"
    ) -> GroupMember:
        """Add a member to a group"""
        member = GroupMember(
            group_id=group_id,
            user_id=user_id,
            role=role
        )
        db.add(member)
        await db.flush()
        return member
    
    @staticmethod
    async def remove_member_from_group(
        db: AsyncSession,
        group_id: UUID,
        user_id: UUID
    ) -> bool:
        """Remove a member from a group"""
        result = await db.execute(
            select(GroupMember).where(
                and_(
                    GroupMember.group_id == group_id,
                    GroupMember.user_id == user_id
                )
            )
        )
        member = result.scalar_one_or_none()
        
        if member:
            await db.delete(member)
            await db.flush()
            return True
        return False
