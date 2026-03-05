# backend/app/websockets/connection_manager.py
"""
WebSocket Connection Manager for CipherChat
Handles real-time messaging with Whisper mode support
"""

import asyncio
import json
from typing import Dict, Set, List, Optional
from uuid import UUID
from datetime import datetime
from fastapi import WebSocket

class ConnectionManager:
    """
    Manages WebSocket connections for real-time messaging.
    
    Key Features:
    - Maintains pool of active user connections
    - Auto-routes whisper messages to specific recipients only
    - Broadcasts regular messages to all chat participants
    - Handles presence management (online/offline status)
    """
    
    def __init__(self):
        """
        Data structures:
        - active_connections: Dict[user_id] -> Set[WebSocket]
          Maps each user to their active WebSocket connections (multiple devices)
        
        - user_chats: Dict[user_id] -> Set[chat_id]
          Tracks which chats each user is currently subscribed to
        """
        self.active_connections: Dict[UUID, Set[WebSocket]] = {}
        self.user_chats: Dict[UUID, Set[UUID]] = {}
    
    async def connect(self, user_id: UUID, websocket: WebSocket):
        """
        Register a new WebSocket connection for a user.
        
        Args:
            user_id: UUID of the connected user
            websocket: The WebSocket connection object
        """
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
            self.user_chats[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        print(f"[CONNECT] User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")
    
    async def disconnect(self, user_id: UUID, websocket: WebSocket):
        """
        Remove a WebSocket connection when user disconnects.
        
        Args:
            user_id: UUID of the disconnecting user
            websocket: The WebSocket connection to remove
        """
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # Clean up empty entries
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                if user_id in self.user_chats:
                    del self.user_chats[user_id]
        
        print(f"[DISCONNECT] User {user_id} disconnected")
    
    async def subscribe_to_chat(self, user_id: UUID, chat_id: UUID):
        """
        Subscribe a user to a specific chat.
        
        Args:
            user_id: UUID of the user
            chat_id: UUID of the chat to subscribe to
        """
        if user_id not in self.user_chats:
            self.user_chats[user_id] = set()
        
        self.user_chats[user_id].add(chat_id)
    
    async def unsubscribe_from_chat(self, user_id: UUID, chat_id: UUID):
        """
        Unsubscribe a user from a specific chat.
        
        Args:
            user_id: UUID of the user
            chat_id: UUID of the chat to unsubscribe from
        """
        if user_id in self.user_chats:
            self.user_chats[user_id].discard(chat_id)
    
    def is_user_online(self, user_id: UUID) -> bool:
        """Check if a user has active connections"""
        return user_id in self.active_connections and len(self.active_connections[user_id]) > 0
    
    async def broadcast_message(
        self,
        message_data: dict,
        chat_id: UUID,
        sender_id: UUID,
        exclude_sender: bool = False
    ):
        """
        Broadcast a message to all subscribers of a chat.
        
        Used for regular (non-whisper) messages.
        
        Args:
            message_data: The message payload to send
            chat_id: UUID of the chat
            sender_id: UUID of the sender
            exclude_sender: If True, don't send to sender
        """
        print(f"[BROADCAST] Message in chat {chat_id} from {sender_id}")
        print(f"[BROADCAST] Active connections: {len(self.active_connections)}")
        
        for user_id, connections in self.active_connections.items():
            # Skip sender if requested
            if exclude_sender and user_id == sender_id:
                continue
            
            # Only send to users subscribed to this chat
            if chat_id not in self.user_chats.get(user_id, set()):
                continue
            
            # Send to all connections of this user (multiple devices)
            for websocket in connections:
                try:
                    await websocket.send_json(message_data)
                except Exception as e:
                    print(f"[ERROR] Failed to send to {user_id}: {e}")
    
    async def whisper_message(
        self,
        message_data: dict,
        chat_id: UUID,
        recipient_ids: List[UUID],
        sender_id: UUID
    ):
        """
        Send a whisper message to specific recipients only.
        
        ⭐ CORE WHISPER LOGIC ⭐
        
        A whisper message in a group chat is visible ONLY to the selected recipients.
        Other group members cannot see or know about the message.
        
        Flow:
        1. Sender selects specific group members as whisper recipients
        2. Message is stored with sender_id and chat_id
        3. WhisperRecipient DB records track which users can see it
        4. This function routes the message ONLY to selected recipients
        5. Other group members listening to same chat DO NOT receive it
        
        Args:
            message_data: The encrypted message payload
            chat_id: UUID of the group chat
            recipient_ids: List of UUIDs who should receive the message
            sender_id: UUID of the sender
        
        Example:
            Group "Project Team" has 20 members
            Sender wants to send message to only 5 team leads
            - Other 15 members don't receive the message
            - read receipts only come from the 5 leads
            - Whisper message doesn't appear in list for other 15
        """
        print(f"[WHISPER] Message in chat {chat_id} from {sender_id}")
        print(f"[WHISPER] Recipients: {recipient_ids}")
        print(f"[WHISPER] Total recipient count: {len(recipient_ids)}")
        
        # Convert list to set for faster lookup
        recipient_set = set(recipient_ids)
        
        # Send to each whisper recipient who is online
        for recipient_id in recipient_set:
            if recipient_id not in self.active_connections:
                print(f"[WHISPER] Recipient {recipient_id} is offline - will queue for delivery")
                continue  # Recipient offline, will be stored in DB for later delivery
            
            connections = self.active_connections[recipient_id]
            print(f"[WHISPER] Sending to {recipient_id} ({len(connections)} connections)")
            
            # Send to all connections of this recipient
            for websocket in connections:
                try:
                    await websocket.send_json(message_data)
                except Exception as e:
                    print(f"[ERROR] Failed to send whisper to {recipient_id}: {e}")
        
        print(f"[WHISPER] Delivery complete")
    
    async def send_personal_message(
        self,
        message_data: dict,
        recipient_id: UUID
    ):
        """
        Send a message directly to a specific user (e.g., typing indicator, presence update).
        
        Args:
            message_data: The message payload
            recipient_id: UUID of the recipient
        """
        if recipient_id not in self.active_connections:
            return  # Recipient not online
        
        connections = self.active_connections[recipient_id]
        for websocket in connections:
            try:
                await websocket.send_json(message_data)
            except Exception as e:
                print(f"[ERROR] Failed to send personal message to {recipient_id}: {e}")
    
    async def broadcast_presence(
        self,
        event_type: str,  # 'online', 'offline'
        user_id: UUID,
        chat_ids: List[UUID] = None
    ):
        """
        Broadcast presence update (online/offline) to relevant users.
        
        Args:
            event_type: Type of event ('online' or 'offline')
            user_id: UUID of the user
            chat_ids: Optional list of chats to broadcast to (if None, all chats)
        """
        presence_data = {
            "type": "presence_update",
            "event": event_type,
            "user_id": str(user_id),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if chat_ids:
            # Broadcast to specific chats
            for chat_id in chat_ids:
                await self.broadcast_message(presence_data, chat_id, user_id, exclude_sender=True)
        else:
            # Broadcast to all connected users
            for user_id_iter, connections in self.active_connections.items():
                if user_id_iter == user_id:
                    continue
                for websocket in connections:
                    try:
                        await websocket.send_json(presence_data)
                    except Exception as e:
                        print(f"[ERROR] Failed to broadcast presence to {user_id_iter}: {e}")
    
    def get_active_users_count(self) -> int:
        """Get total number of active users"""
        return len(self.active_connections)
    
    def get_active_connections_count(self) -> int:
        """Get total number of active WebSocket connections"""
        return sum(len(conns) for conns in self.active_connections.values())

# Global instance
manager = ConnectionManager()
