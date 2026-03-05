# backend/app/main.py
"""
CipherChat Backend - FastAPI Application
Main entry point for the WebSocket and REST API server
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
import json
import logging
from uuid import UUID
from typing import List

from app.core.config import get_settings
from app.db.database import get_db, init_db, close_db
from app.core.security import verify_token
from app.websockets import manager
from app.services.message_service import MessageService
from app.services.chat_service import ChatService
from app.services.group_service import GroupService
from app.services.user_service import UserService
from app.schemas.message import MessageCreate, WhisperMessageCreate
from app.models.chat import ChatType

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup and Shutdown
@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    logger.info("Starting up CipherChat backend...")
    await init_db()

@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    logger.info("Shutting down CipherChat backend...")
    await close_db()

# Health Check Endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "active_users": manager.get_active_users_count(),
        "active_connections": manager.get_active_connections_count()
    }

# ============================================================================
# WEBSOCKET ENDPOINT - Real-time Messaging
# ============================================================================

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(
    user_id: str,
    websocket: WebSocket,
    token: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    WebSocket endpoint for real-time messaging.
    
    Connection:
    - ws://localhost:8000/ws/{user_id}?token={jwt_token}
    
    Message Types:
    1. subscribe - Subscribe to a chat
    2. unsubscribe - Unsubscribe from a chat
    3. message - Send a regular message
    4. whisper - Send a whisper message (group only)
    5. typing - Send typing indicator
    6. presence - Update online status
    
    Authentication:
    - JWT token must be provided as query parameter
    - Token must contain matching user_id
    """
    
    # Verify JWT token
    if not token:
        await websocket.close(code=4001, reason="No authentication token")
        return
    
    token_data = verify_token(token)
    if not token_data or token_data.get("sub") != user_id:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    # Parse user_id
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        await websocket.close(code=4002, reason="Invalid user ID")
        return
    
    # Connect
    await manager.connect(user_uuid, websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            message_type = message.get("type")
            
            logger.info(f"Received {message_type} from {user_id}")
            
            # ====================================================================
            # SUBSCRIPTION MANAGEMENT
            # ====================================================================
            
            if message_type == "subscribe":
                """Subscribe to a chat channel"""
                chat_id_str = message.get("chat_id")
                try:
                    chat_id = UUID(chat_id_str)
                except ValueError:
                    await websocket.send_json({"error": "Invalid chat ID"})
                    continue
                
                await manager.subscribe_to_chat(user_uuid, chat_id)
                logger.info(f"User {user_id} subscribed to chat {chat_id}")
            
            elif message_type == "unsubscribe":
                """Unsubscribe from a chat channel"""
                chat_id_str = message.get("chat_id")
                try:
                    chat_id = UUID(chat_id_str)
                except ValueError:
                    continue
                
                await manager.unsubscribe_from_chat(user_uuid, chat_id)
                logger.info(f"User {user_id} unsubscribed from chat {chat_id}")
            
            # ====================================================================
            # REGULAR MESSAGE
            # ====================================================================
            
            elif message_type == "message":
                """Handle regular message (non-whisper)"""
                try:
                    chat_id_str = message.get("chat_id")
                    encrypted_content = message.get("encrypted_content")
                    msg_type = message.get("message_type", "text")
                    
                    if not chat_id_str or not encrypted_content:
                        await websocket.send_json({"error": "Missing required fields"})
                        continue
                    
                    chat_id = UUID(chat_id_str)
                    
                    # Verify user is in chat
                    is_member = await ChatService.is_user_in_chat(db, chat_id, user_uuid)
                    if not is_member:
                        await websocket.send_json({"error": "Not a member of this chat"})
                        continue
                    
                    # Create message in database
                    message_create = MessageCreate(
                        chat_id=chat_id,
                        encrypted_content=encrypted_content,
                        message_type=msg_type
                    )
                    
                    db_message = await MessageService.create_message(
                        db, user_uuid, message_create
                    )
                    await db.commit()
                    
                    # Prepare broadcast payload
                    broadcast_payload = {
                        "type": "message",
                        "message_id": str(db_message.id),
                        "chat_id": str(chat_id),
                        "sender_id": str(user_uuid),
                        "encrypted_content": encrypted_content,
                        "message_type": msg_type,
                        "created_at": db_message.created_at.isoformat()
                    }
                    
                    # Broadcast to all subscribers
                    await manager.broadcast_message(
                        broadcast_payload,
                        chat_id,
                        user_uuid
                    )
                    
                    logger.info(f"Message {db_message.id} broadcasted to chat {chat_id}")
                
                except Exception as e:
                    logger.error(f"Error handling message: {e}")
                    await websocket.send_json({"error": str(e)})
            
            # ====================================================================
            # WHISPER MESSAGE (GROUP ONLY)
            # ⭐ KEY FEATURE: Selective messaging to group members
            # ====================================================================
            
            elif message_type == "whisper":
                """
                Handle whisper message (visible only to selected recipients).
                
                Payload:
                {
                    "type": "whisper",
                    "chat_id": "uuid",
                    "group_id": "uuid",
                    "encrypted_content": "base64_encrypted_text",
                    "whisper_recipient_ids": ["uuid1", "uuid2", ...],
                    "message_type": "text"
                }
                
                Key Behavior:
                - Message is stored in database with group_id
                - whisper_recipients table tracks authorized viewers
                - Only selected recipients receive the message via WebSocket
                - Other group members have NO knowledge of the message
                - Read receipts only come from authorized recipients
                """
                
                try:
                    chat_id_str = message.get("chat_id")
                    group_id_str = message.get("group_id")
                    encrypted_content = message.get("encrypted_content")
                    whisper_recipient_ids_str = message.get("whisper_recipient_ids", [])
                    msg_type = message.get("message_type", "text")
                    
                    if not chat_id_str or not group_id_str or not encrypted_content:
                        await websocket.send_json({"error": "Missing required whisper fields"})
                        continue
                    
                    chat_id = UUID(chat_id_str)
                    group_id = UUID(group_id_str)
                    
                    # Convert recipient IDs to UUIDs
                    whisper_recipient_ids = [UUID(rid) for rid in whisper_recipient_ids_str]
                    
                    # Verify sender is in group
                    sender_is_member = await GroupService.is_user_group_member(db, group_id, user_uuid)
                    if not sender_is_member:
                        await websocket.send_json({"error": "You are not a member of this group"})
                        continue
                    
                    # Get all group members for validation
                    group_members = await GroupService.get_group_members(db, group_id)
                    
                    # Create whisper message in database
                    whisper_message_create = WhisperMessageCreate(
                        chat_id=chat_id,
                        group_id=group_id,
                        encrypted_content=encrypted_content,
                        whisper_recipient_ids=whisper_recipient_ids,
                        message_type=msg_type
                    )
                    
                    db_message, whisper_recipients = await MessageService.create_whisper_message(
                        db,
                        user_uuid,
                        whisper_message_create,
                        group_members
                    )
                    await db.commit()
                    
                    # Prepare whisper payload
                    whisper_payload = {
                        "type": "whisper",
                        "message_id": str(db_message.id),
                        "chat_id": str(chat_id),
                        "group_id": str(group_id),
                        "sender_id": str(user_uuid),
                        "encrypted_content": encrypted_content,
                        "message_type": msg_type,
                        "is_whisper": True,
                        "created_at": db_message.created_at.isoformat()
                    }
                    
                    # Send ONLY to whisper recipients
                    # ⭐ This is the key: OTHER group members do NOT receive this
                    await manager.whisper_message(
                        whisper_payload,
                        chat_id,
                        whisper_recipient_ids,
                        user_uuid
                    )
                    
                    logger.info(
                        f"Whisper message {db_message.id} sent to {len(whisper_recipient_ids)} "
                        f"recipients in group {group_id}"
                    )
                
                except ValueError as e:
                    logger.error(f"Validation error in whisper: {e}")
                    await websocket.send_json({"error": str(e)})
                except Exception as e:
                    logger.error(f"Error handling whisper: {e}")
                    await websocket.send_json({"error": str(e)})
            
            # ====================================================================
            # PRESENCE UPDATE
            # ====================================================================
            
            elif message_type == "presence":
                """Update online/offline status"""
                status = message.get("status")  # 'online', 'offline'
                logger.info(f"User {user_id} presence update: {status}")
            
            # ====================================================================
            # TYPING INDICATOR
            # ====================================================================
            
            elif message_type == "typing":
                """Send typing indicator to chat"""
                chat_id_str = message.get("chat_id")
                try:
                    chat_id = UUID(chat_id_str)
                except ValueError:
                    continue
                
                typing_payload = {
                    "type": "typing",
                    "chat_id": str(chat_id),
                    "user_id": str(user_uuid)
                }
                
                await manager.broadcast_message(
                    typing_payload,
                    chat_id,
                    user_uuid,
                    exclude_sender=True
                )
    
    except WebSocketDisconnect:
        await manager.disconnect(user_uuid, websocket)
        logger.info(f"User {user_id} disconnected")
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await manager.disconnect(user_uuid, websocket)

# ============================================================================
# REST ENDPOINTS
# ============================================================================

@app.post("/api/auth/register")
async def register(user_data: dict = Body(...), db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    try:
        from app.schemas.user import UserCreate
        user_create = UserCreate(**user_data)
        
        # Check if user exists
        if await UserService.user_exists(db, username=user_create.username, email=user_create.email):
            return JSONResponse(
                status_code=400,
                content={"error": "User already exists"}
            )
        
        user = await UserService.create_user(db, user_create)
        await db.commit()
        
        return {"user_id": str(user.id), "username": user.username}
    
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return JSONResponse(
            status_code=400,
            content={"error": str(e)}
        )

@app.get("/api/status")
async def get_status():
    """Get server status"""
    return {
        "status": "online",
        "active_users": manager.get_active_users_count(),
        "active_connections": manager.get_active_connections_count()
    }

# Include more REST endpoints as needed
# - /api/auth/login
# - /api/users/profile
# - /api/chats/list
# - /api/groups/list
# - /api/messages/history
# - /api/media/upload

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
