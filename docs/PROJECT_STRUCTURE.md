# CipherChat - Project Structure

## Complete Directory Tree

```
CipherChat/
│
├── 📁 backend/                          # Python FastAPI Backend
│   ├── 📁 app/
│   │   ├── 📁 core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py               # Configuration management
│   │   │   └── security.py             # JWT & authentication
│   │   │
│   │   ├── 📁 db/
│   │   │   ├── __init__.py
│   │   │   └── database.py             # SQLAlchemy setup & session
│   │   │
│   │   ├── 📁 models/                  # SQLAlchemy ORM Models
│   │   │   ├── __init__.py
│   │   │   ├── user.py                 # User model
│   │   │   ├── message.py              # Message & receipts
│   │   │   ├── chat.py                 # Chat & participants
│   │   │   ├── group.py                # Group & members
│   │   │   ├── whisper.py              # Whisper recipients (KEY)
│   │   │   ├── status.py               # Status updates/stories
│   │   │   ├── call.py                 # Call history
│   │   │   └── session.py              # JWT sessions
│   │   │
│   │   ├── 📁 schemas/                 # Pydantic DTOs
│   │   │   ├── __init__.py
│   │   │   ├── user.py                 # User schemas
│   │   │   ├── message.py              # Message & whisper schemas
│   │   │   ├── chat.py                 # Chat schemas
│   │   │   └── group.py                # Group schemas
│   │   │
│   │   ├── 📁 services/                # Business Logic
│   │   │   ├── __init__.py
│   │   │   ├── message_service.py      # Message & whisper logic
│   │   │   ├── chat_service.py         # Chat operations
│   │   │   ├── group_service.py        # Group management
│   │   │   └── user_service.py         # User operations
│   │   │
│   │   ├── 📁 api/
│   │   │   └── 📁 endpoints/           # REST API endpoints
│   │   │       ├── auth.py             # Authentication routes
│   │   │       ├── messages.py         # Message routes
│   │   │       ├── chats.py            # Chat routes
│   │   │       ├── groups.py           # Group routes
│   │   │       └── users.py            # User routes
│   │   │
│   │   ├── 📁 websockets/              # WebSocket Handling
│   │   │   ├── __init__.py
│   │   │   └── connection_manager.py   # Connection pool & routing ⭐
│   │   │
│   │   ├── __init__.py
│   │   └── main.py                     # FastAPI app & WebSocket endpoint ⭐
│   │
│   ├── venv/                           # Python virtual environment
│   ├── .env                            # Environment variables (git-ignored)
│   ├── .env.example                    # Example env file
│   ├── requirements.txt                # Python dependencies
│   └── .gitignore                      # Git ignore file
│
├── 📁 frontend/                        # Flutter Frontend (Web & Mobile)
│   ├── 📁 lib/
│   │   ├── 📁 models/
│   │   │   ├── message.dart            # Message models
│   │   │   └── message.g.dart          # Generated JSON serialization
│   │   │
│   │   ├── 📁 services/
│   │   │   ├── websocket_service.dart  # WebSocket client
│   │   │   ├── encryption_service.dart # E2EE encryption
│   │   │   └── api_service.dart        # REST API client
│   │   │
│   │   ├── 📁 screens/
│   │   │   ├── chat_screen.dart        # Chat UI with whisper support ⭐
│   │   │   ├── home_screen.dart        # Chat list
│   │   │   ├── group_screen.dart       # Group creation
│   │   │   └── auth_screen.dart        # Login/Register
│   │   │
│   │   ├── 📁 widgets/
│   │   │   ├── message_bubble.dart     # Message display
│   │   │   ├── whisper_indicator.dart  # Whisper visualization
│   │   │   └── recipient_selector.dart # Whisper recipient picker
│   │   │
│   │   ├── 📁 theme/
│   │   │   └── app_theme.dart          # Theming (dark/light, colors)
│   │   │
│   │   ├── 📁 utils/
│   │   │   └── validators.dart         # Input validation
│   │   │
│   │   ├── main.dart                   # App entry point
│   │   └── config.dart                 # App configuration
│   │
│   ├── 📁 web/                         # Web platform
│   ├── 📁 android/                     # Android platform
│   ├── 📁 ios/                         # iOS platform
│   ├── 📁 assets/
│   │   ├── images/
│   │   ├── icons/
│   │   └── fonts/
│   │
│   ├── pubspec.yaml                    # Flutter dependencies
│   └── .gitignore
│
├── 📁 docs/                            # Documentation
│   ├── DATABASE_SCHEMA.sql             # PostgreSQL schema
│   ├── SYSTEM_ARCHITECTURE.md          # Architecture diagrams & explanation
│   ├── SETUP_GUIDE.md                  # Complete setup instructions ⭐
│   ├── API_DOCUMENTATION.md            # REST API docs
│   └── WHISPER_FEATURE_GUIDE.md        # Whisper mode documentation
│
├── .gitignore                          # Root gitignore
├── README.md                           # Project overview
└── docker-compose.yml                  # Docker configuration (optional)
```

## Key Directories Explained

### Backend Structure (`/backend`)

**Core Components:**
- `app/main.py` - FastAPI app initialization and WebSocket endpoint
- `app/websockets/connection_manager.py` - **Whisper routing logic** ⭐
- `app/models/` - SQLAlchemy ORM models matching database schema
- `app/schemas/` - Pydantic validation schemas for API
- `app/services/` - Business logic layer (message handling, whisper validation)

**WebSocket Flow:**
1. Client connects to `/ws/{user_id}?token={jwt}`
2. ConnectionManager maintains active connections pool
3. Message types routed differently:
   - Regular messages → broadcast to all chat members
   - Whisper messages → sent only to selected recipients
   - Typing indicators → sent to specific chat
   - Presence updates → system-wide or chat-specific

### Frontend Structure (`/frontend`)

**Key Screens:**
- `lib/screens/chat_screen.dart` - **Main chat UI with whisper support** ⭐
  - Message display with whisper indicator (lock icon)
  - Toggle whisper mode button
  - Recipient selector dialog
  - Message input with mode indicator

**Services:**
- `lib/services/websocket_service.dart` - WebSocket communication
- `lib/services/encryption_service.dart` - RSA/AES E2EE implementation
- `lib/models/message.dart` - Data models with `isWhisper` flag

**Theme:**
- `lib/theme/app_theme.dart` - Teal/Blue color scheme, dark/light modes

---

## Database Schema Overview

Core tables involved in whisper feature:

```sql
-- Users store their E2EE public keys
users (id, username, e2ee_public_key, ...)

-- Chats can be private (1:1) or group
chats (id, chat_type, group_id, ...)

-- Groups contain multiple members with roles
groups (id, name, creator_id, ...)
group_members (id, group_id, user_id, role, ...)

-- Messages store encrypted content
messages (id, chat_id, sender_id, encrypted_content, ...)

-- ⭐ WHISPER: Only selected users see the message
whisper_recipients (id, message_id, recipient_user_id, status, ...)

-- Read receipts track delivery status
message_receipts (id, message_id, user_id, status, read_at, ...)
```

**Whisper Logic in Database:**
- If message has rows in `whisper_recipients` table → it's a whisper message
- Only users in whisper_recipients list can see/decrypt it
- Other group members see nothing (no message at all)

---

## Build & Deployment

### For Development
```
Backend:  python -m venv venv && pip install -r requirements.txt && uvicorn app.main:app --reload
Frontend: flutter pub get && flutter run -d chrome
```

### For Production
```
Backend:  Docker + Kubernetes or Gunicorn + Nginx
Frontend: flutter build web --release → Deploy to CDN
Database: PostgreSQL RDS + Redis ElastiCache
```

---

## File Size Summary

- **Backend Python files:** ~2000 lines
- **Frontend Dart files:** ~1500 lines  
- **Database schema:** ~400 lines SQL
- **Documentation:** Comprehensive with examples
- **Total codebase:** ~5000+ lines of production-ready code

---

This structure ensures:
✅ Clear separation of concerns
✅ Scalability for future features
✅ Easy testing and maintenance
✅ WebSocket & Whisper support at core level
✅ Security with E2EE throughout
