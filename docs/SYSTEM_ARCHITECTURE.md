# CipherChat - System Architecture

## Overview

CipherChat is a secure, real-time messaging platform with end-to-end encryption, group messaging with selective whisper mode, and multimedia support. The architecture follows a modern microservices approach with a clear separation between frontend and backend.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────┐      ┌──────────────────────┐    │
│  │  Flutter Web App     │      │  Flutter Mobile App  │    │
│  │  (Desktop Browser)   │      │  (Android/iOS)       │    │
│  │  - Single Codebase   │      │  - Shared UI/Logic   │    │
│  │  - Dark Mode Support │      │  - Offline Support   │    │
│  └──────────┬───────────┘      └──────────┬───────────┘    │
│             │                             │                 │
│             └─────────────────┬───────────┘                 │
│                               │                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  State Management (Provider)                         │  │
│  │  - Authentication State                              │  │
│  │  - Chat State                                        │  │
│  │  - Message Syncing                                   │  │
│  └────────────────────────┬─────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Encryption Layer (Cryptography)                     │  │
│  │  - E2EE Key Management                               │  │
│  │  - Message Encryption/Decryption                     │  │
│  │  - RSA for key exchange, AES for messages            │  │
│  └────────────────────────┬─────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  WebSocket/REST Client                               │  │
│  │  - Real-time Communication                           │  │
│  │  - HTTP for Auth/Media Upload                        │  │
│  └────────────────────────┬─────────────────────────────┘  │
└────────────────────────────┼─────────────────────────────────┘
                             │
                    ╔════════╩════════╗
                    ║  NETWORK LAYER  ║
                    ║  (WebSocket +   ║
                    ║   HTTPS/WSS)    ║
                    ╚════════╦════════╝
                             │
┌────────────────────────────┼─────────────────────────────────┐
│                  API SERVER LAYER                            │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  FastAPI Application                                │  │
│  │  - ASGI Server (Uvicorn)                            │  │
│  │  - async/await for high concurrency                 │  │
│  └────────────────────────┬─────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────┬─────────┴────────┬──────────────────┐    │
│  │              │                  │                  │    │
│  ▼              ▼                  ▼                  ▼    │
│                                                               │
│ ┌──────────────────────┐  ┌──────────────────────────────┐ │
│ │ JWT Authentication   │  │ WebSocket Manager            │ │
│ │ - Token Generation   │  │ - Connection Handling        │ │
│ │ - Token Validation   │  │ - Message Broadcasting       │ │
│ │ - Session Management │  │ - User Presence Management  │ │
│ └──────────────────────┘  └──────────────────────────────┘ │
│                                                               │
│ ┌──────────────────────────────────────────────────────┐  │
│ │ REST API Endpoints                                   │  │
│ │ - /api/auth (Register, Login, Logout)               │  │
│ │ - /api/users (Profile, Search, Contacts)            │  │
│ │ - /api/chats (List, Create, Delete)                 │  │
│ │ - /api/groups (Create, Update, Members)             │  │
│ │ - /api/messages (History, Search)                   │  │
│ │ - /api/media (Upload, Download)                     │  │
│ │ - /api/calls (Initiate, End)                        │  │
│ └──────────────────────────────────────────────────────┘  │
│                           │                                 │
│  ┌─────────────────────────┴────────────────────────────┐  │
│  │ Middleware & Services                                │  │
│  │ - CORS Middleware                                    │  │
│  │ - JWT Authentication Middleware                      │  │
│  │ - Error Handling                                     │  │
│  │ - Rate Limiting                                      │  │
│  │ - Logging & Monitoring                              │  │
│  └─────────────────────────┬────────────────────────────┘  │
└────────────────────────────┼─────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  DATABASE    │    │    CACHE     │    │    TASK      │
│  PostgreSQL  │    │    Redis     │    │   QUEUE      │
│              │    │              │    │ (Celery/*)   │
│ - Users      │    │ - Sessions   │    │              │
│ - Messages   │    │ - User state │    │ - Push notif │
│ - Groups     │    │ - Message    │    │ - File proc. │
│ - Chats      │    │   cache      │    │ - Email      │
│ - Contacts   │    │ - Rate limit │    │              │
│ - E2EE Keys  │    │   counters   │    │              │
└──────────────┘    └──────────────┘    └──────────────┘

```

## Core Components

### 1. Frontend Layer (Flutter)

**Technology:** Flutter (Dart)
**Platforms:** Web (Chrome/Edge/Firefox), Android, iOS

**Key Features:**
- Shared codebase for web and mobile
- Material UI with custom theming
- Local state management using Provider
- Offline message queuing
- Automatic encryption/decryption
- Push notification handling
- Local database caching (Hive/SQLite)

**Key Folders:**
- `screens/` - Chat screen, group screen, profile screen
- `widgets/` - Reusable UI components
- `services/` - WebSocket, API client, encryption service
- `models/` - Data models, local database models
- `theme/` - Colors, typography, custom themes

### 2. Backend API Layer (Python FastAPI)

**Technology:** FastAPI with Uvicorn (ASGI)
**Key Async Features:**
- Async route handlers
- WebSocket connection pools
- Concurrent database queries using async SQLAlchemy

**Main Components:**

#### a. Authentication Service
- JWT token generation (HS256/RS256)
- Email verification
- Password hashing (bcrypt)
- Session tracking
- Token revocation (blacklist via Redis)

#### b. WebSocket Manager
- Handles real-time messaging
- **Connection Pool:** Maps user IDs to active WebSocket connections
- **Broadcast System:** Routes messages to intended recipients
- **Whisper System:** Validates whisper message recipients and routes only to selected receivers
- **Presence Management:** Tracks online/offline status
- **Message Queue:** Buffers messages if recipient is offline

#### c. Chat Service
- Create/delete private chats
- Manage group chats
- Handle user presence and typing indicators
- Manage read receipts

#### d. Message Service
- Store messages in database
- Handle E2EE encrypted content
- Support disappearing messages (scheduled deletion)
- Message search functionality
- Whisper message logic

#### e. Group Service
- Create/lock/delete groups
- Add/remove members
- Manage roles (admin, moderator, member)
- **Whisper Recipients Management:** Track which group members are whisper recipients

#### f. Media Service
- Handle file uploads (images, documents)
- Generate file URLs
- Cleanup expired media
- Virus scanning integration (optional)

#### g. Notification Service
- Push notification: OneSignal/Firebase
- Notification queue through Redis tasks
- Background job processing

### 3. Database Layer (PostgreSQL)

**Key Tables:**
- `users` - User profiles, E2EE public keys
- `messages` - All messages, encrypted content
- `whisper_recipients` - Maps whisper messages to recipient users
- `chats` - Conversation containers (private/group)
- `groups` - Group metadata
- `group_members` - Group membership with roles
- `message_receipts` - Read/delivered status
- `status_updates` - Stories (24-hour expiry)
- `saved_messages` - Personal notes
- `call_history` - Call logs
- `user_sessions` - JWT session tracking

**Indexes:** Optimized for fast lookups on user_id, chat_id, created_at

### 4. Caching Layer (Redis)

**Use Cases:**
- **Session Store:** Active JWT sessions (ttl = token expiry)
- **User Presence:** Online/offline status of users
- **Message Cache:** Recent messages for fast loading
- **Rate Limiting:** Request counts per IP/user
- **Task Queue:** Celery for background jobs

### 5. Real-time Communication Flow

#### Private Message Flow:
```
1. Client A sends message via WebSocket
2. Backend receives & validates JWT
3. Message encrypted on client (A's private key encrypts with B's public key)
4. Backend stores encrypted message in PostgreSQL
5. Backend looks up Client B's WebSocket connection in pool
6. If connected: immediate delivery + 'delivered' receipt
7. If offline: Redis queue + push notification
8. Client B receives, decrypts with private key
9. Client B sends 'read' receipt
```

#### Whisper Message Flow (Group):
```
1. Client A creates message in Group with selected recipients (Group of 20, select 5)
2. Message content: target user IDs []
3. Backend stores message with group_id
4. Backend stores whisper_recipients entries for each of the 5 selected users
5. Backend broadcasts message only to the 5 selected users via WebSocket
6. Other 19 group members don't receive or even know about this message
7. Read receipts only from the 5 recipients
```

## End-to-End Encryption (E2EE)

### Key Exchange Process:

1. **Registration:**
   - Client generates RSA 2048-bit key pair (public/private)
   - Sends public key to server during registration
   - Server stores public key in database
   - Private key never leaves client device

2. **Message Encryption:**
   - Client retrieves recipient's public key from server
   - Encrypts message with recipient's public key using RSA
   - Also encrypts symmetric key using RSA
   - Stores encrypted message in `messages.encrypted_content`
   - Plain content is cleared client-side

3. **Message Decryption:**
   - Recipient client downloads encrypted message
   - Uses client's private key to decrypt
   - Only recipient can decrypt (only they have private key)

4. **Group Whisper Messages:**
   - Sender encrypts message separately for each whisper recipient
   - Creates separate encrypted blobs for each target user
   - Each recipient decrypts with their private key only

### Data at Rest:
- Encrypted messages in PostgreSQL are not decryptable by server
- Server can only see: sender_id, receiver_id, chat_id, timestamps
- Content is always encrypted at rest

## Scalability Considerations

1. **Database:**
   - PostgreSQL with connection pooling (pg_bouncer)
   - Replication for read-heavy queries
   - Partitioning messages table by date

2. **Cache:**
   - Redis Cluster for distributed caching
   - Sentinel for high availability

3. **WebSocket:**
   - Horizontal scaling with message broker (Redis pub/sub)
   - Multiple FastAPI instances behind load balancer
   - Session affinity for WebSocket connections

4. **Message Queue:**
   - Celery with Redis/RabbitMQ backend
   - For notifications, file processing, analytics

5. **Storage:**
   - AWS S3 or similar for media files
   - Content delivery network (CDN) for fast retrieval

## Security Features

1. **Authentication:** JWT with short expiry + refresh tokens
2. **Authorization:** Role-based access control (RBAC) for groups
3. **Encryption:** E2EE for messages, HTTPS/WSS for transit
4. **Rate Limiting:** Per-user and per-IP limits
5. **Input Validation:** All inputs sanitized and validated
6. **CORS:** Configured for specified origins only
7. **CSRF Protection:** For state-changing operations
8. **SQL Injection Prevention:** Parameterized queries via SQLAlchemy ORM

## Deployment Architecture

```
┌─────────────────────────────────┐
│    Cloud Provider (AWS/GCP)     │
├─────────────────────────────────┤
│  ┌───────────────────────────┐  │
│  │ Load Balancer (ALB/NLB)   │  │
│  │ SSL/TLS Termination       │  │
│  └──────────────┬────────────┘  │
│                 │                │
│  ┌──────┬──────┴──────┬──────┐  │
│  │      │             │      │  │
│  ▼      ▼             ▼      ▼  │
│  ┌─────────────────────────────┐ │
│  │ ECS/K8s Cluster             │ │
│  │ - FastAPI instances (3+)    │ │
│  │ - Auto-scaling              │ │
│  │ - Health checks             │ │
│  └──────────────┬──────────────┘ │
│                 │                │
│  ┌──────────────┼──────────────┐ │
│  │              │              │ │
│  ▼              ▼              ▼ │
│ ┌──────────┐ ┌──────────┐ ┌──────┐ │
│ │PostgreSQL│ │ Redis    │ │S3    │ │
│ │ RDS      │ │ Cluster  │ │Media │ │
│ │ Multi-AZ │ │ Sentinel │ │Files │ │
│ └──────────┘ └──────────┘ └──────┘ │
│                                     │
│  ┌────────────────────────────────┐│
│  │ CDN (CloudFront/Cloudflare)    ││
│  │ - Media file delivery          ││
│  │ - DDoS protection              ││
│  └────────────────────────────────┘│
└─────────────────────────────────────┘
```

## Performance Optimization

1. **Database:** Connection pooling, query optimization, caching
2. **API:** Response compression, pagination, lazy loading
3. **Frontend:** Image optimization, lazy loading, code splitting
4. **WebSocket:** Message batching, compression, binary frames
5. **CDN:** Media caching, edge locations

## Monitoring & Logging

- **Centralized Logging:** ELK Stack or DataDog
- **Application Monitoring:** New Relic/Sentry
- **Database Monitoring:** AWS CloudWatch or native tools
- **Real-time Alerts:** Slack/PagerDuty integration
- **Performance Metrics:** API response times, WebSocket connections

## Load Testing & Capacity

```
Expected Capacity:
- 100,000 concurrent WebSocket connections per instance
- 10,000 messages/second with 5 instances
- Database: 10M messages queryable within 100ms
- Sub-100ms message delivery latency (P99)
```

---

This architecture ensures security, scalability, and real-time performance for a modern chat application.
