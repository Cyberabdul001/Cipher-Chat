# CipherChat - Complete Setup & Installation Guide

## System Requirements

### Backend Requirements
- Python 3.10+
- PostgreSQL 12+
- Redis 6+
- pip or conda

### Frontend Requirements
- Flutter 3.10+
- Dart 3.0+
- Android SDK (for mobile) or just web support
- A modern web browser

### Development Tools
- Git
- VS Code or similar IDE
- Postman (for API testing)

---

## Part 1: Backend Setup (Python FastAPI)

### Step 1: Create and Navigate to Backend Directory

```bash
cd e:/ABDULLAH/Download/CipherChat/backend
```

### Step 2: Create Python Virtual Environment

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **SQLAlchemy** - ORM with async support
- **asyncpg** - PostgreSQL async driver
- **cryptography** - For JWT and encryption
- **redis** - Redis client
- **pydantic** - Data validation

### Step 4: Configure PostgreSQL Database

**Install PostgreSQL** (if not already installed):
- Download from https://www.postgresql.org/download/
- Follow installation instructions for your OS

**Create database and user:**

```bash
# On Windows (open Command Prompt or PowerShell)
psql -U postgres

# On macOS/Linux (open Terminal)
sudo -u postgres psql
```

Then run these SQL commands:

```sql
-- Create database
CREATE DATABASE cipher_chat;

-- Create user
CREATE USER cipherchat_user WITH PASSWORD 'your-secure-password';

-- Grant privileges
ALTER ROLE cipherchat_user SET client_encoding TO 'utf8';
ALTER ROLE cipherchat_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE cipherchat_user SET default_transaction_deferrable TO on;
ALTER ROLE cipherchat_user SET default_transaction_read_committed TO off;
GRANT ALL PRIVILEGES ON DATABASE cipher_chat TO cipherchat_user;

-- Exit
\q
```

### Step 5: Install and Configure Redis

**On Windows:**
- Download from: https://github.com/microsoftarchive/redis/releases
- Or use WSL with: `wsl redis-server`
- Or use Docker: `docker run -d -p 6379:6379 redis:latest`

**On macOS:**
```bash
brew install redis
brew services start redis
```

**On Linux:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
```

### Step 6: Configure Environment Variables

Create `.env` file in `backend/` directory:

```env
# Database
DATABASE_URL=postgresql+asyncpg://cipherchat_user:your-secure-password@localhost:5432/cipher_chat

# Redis
REDIS_URL=redis://localhost:6379

# JWT
JWT_SECRET=your-super-secret-key-change-in-production-use-openssl-rand-hex-32
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
JWT_REFRESH_EXPIRATION_DAYS=7

# App
DEBUG=True
APP_NAME=CipherChat
APP_VERSION=1.0.0

# CORS (for development)
CORS_ORIGINS=["http://localhost:3000","http://localhost:8080","http://localhost:8081"]

# Email (for notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Security
PASSWORD_MIN_LENGTH=8
```

**Generate secure JWT secret:**
```bash
# On Windows (PowerShell)
python -c "import secrets; print(secrets.token_hex(32))"

# On macOS/Linux
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### Step 7: Initialize Database Schema

```bash
# The database schema will be created when the app starts
# OR manually run this SQL file:
# psql -U cipherchat_user -d cipher_chat -f docs/DATABASE_SCHEMA.sql
```

### Step 8: Run the FastAPI Server

```bash
# From backend directory
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Test the server:**
- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Part 2: Frontend Setup (Flutter)

### Step 1: Install Flutter

**Download Flutter SDK:**
- Visit: https://flutter.dev/docs/get-started/install
- Download the stable release for your OS
- Extract to a suitable location

**Add Flutter to PATH:**

**On Windows:**
1. Extract Flutter to `C:\flutter`
2. Add `C:\flutter\bin` to your system PATH
3. Restart terminal/PowerShell

**On macOS:**
```bash
export PATH="$PATH:~/flutter/bin"
# Add this to ~/.zshrc or ~/.bash_profile
```

**On Linux:**
```bash
export PATH="$PATH:~/flutter/bin"
# Add this to ~/.bashrc
```

**Verify installation:**
```bash
flutter --version
dart --version
```

### Step 2: Navigate to Frontend Directory

```bash
cd e:/ABDULLAH/Download/CipherChat/frontend
```

### Step 3: Get Flutter Dependencies

```bash
flutter pub get
```

This downloads and installs all packages listed in `pubspec.yaml`:
- WebSocket support
- Encryption libraries
- State management (Provider)
- UI components
- And more

### Step 4: Generate JSON Serialization Code

```bash
flutter pub run build_runner build
```

This generates:
- `message.g.dart` (JSON serialization)
- Other generated model files

**For continuous development:**
```bash
flutter pub run build_runner watch
```

### Step 5: Verify Flutter Setup

```bash
flutter doctor
```

**Expected output should show:**
- ✓ Flutter (Channel stable)
- ✓ Dart
- Web support (or Android/iOS if targeting mobile)

### Step 6: Run the Flutter App

**For Web (Browser):**
```bash
# Enable web if not already enabled
flutter config --enable-web

# Run on web
flutter run -d chrome
```

**For Android:**
```bash
# Requires Android emulator or physical device
flutter run -d emulator-5554  # or your device ID
```

**For iOS (macOS only):**
```bash
flutter run -d ios
```

**Get list of connected devices:**
```bash
flutter devices
```

### Step 7: Update Backend URL in Flutter

In `lib/services/websocket_service.dart`, update:

```dart
final String serverUrl = 'http://localhost:8000';
```

And in `lib/screens/chat_screen.dart`:
```dart
final WebSocketService _webSocketService = WebSocketService(
  userId: widget.currentUserId,
  token: 'your-jwt-token',
  serverUrl: 'http://localhost:8000',
);
```

---

## Part 3: Running the Complete Application

### Terminal 1: Database & Redis

**PostgreSQL (if not running as service):**
```bash
# Windows
C:\Program Files\PostgreSQL\15\bin\pg_ctl.exe start -D "C:\Program Files\PostgreSQL\15\data"

# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

**Redis:**
```bash
# Windows (if using WSL or local)
redis-server

# macOS
brew services start redis

# Linux
redis-server

# Docker
docker run -d -p 6379:6379 redis:latest
```

### Terminal 2: Run Backend Server

```bash
cd backend
venv\Scripts\activate  # or source venv/bin/activate on macOS/Linux
uvicorn app.main:app --reload
```

✅ Backend running at `http://localhost:8000`
✅ WebSocket at `ws://localhost:8000/ws/{user_id}`

### Terminal 3: Run Frontend App

```bash
cd frontend
flutter run -d chrome  # or your target platform
```

✅ Frontend running at `http://localhost:57373` (or similar)

---

## Part 4: Testing the Application

### 1. Register a User

From Flask shell or Postman:

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "full_name": "John Doe",
    "e2ee_public_key": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"
  }'
```

### 2. Login and Get JWT Token

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

Response includes JWT token.

### 3. Connect WebSocket

In Flutter or Postman WebSocket client:

```
ws://localhost:8000/ws/{user_id}?token={jwt_token}
```

### 4. Subscribe to Chat

```json
{
  "type": "subscribe",
  "chat_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

### 5: Send Regular Message

```json
{
  "type": "message",
  "chat_id": "123e4567-e89b-12d3-a456-426614174000",
  "encrypted_content": "base64-encrypted-message-content",
  "message_type": "text"
}
```

### 6: Send Whisper Message (Group Only)

```json
{
  "type": "whisper",
  "chat_id": "123e4567-e89b-12d3-a456-426614174000",
  "group_id": "223e4567-e89b-12d3-a456-426614174001",
  "encrypted_content": "secret-message-encrypted",
  "whisper_recipient_ids": [
    "323e4567-e89b-12d3-a456-426614174002",
    "423e4567-e89b-12d3-a456-426614174003"
  ],
  "message_type": "text"
}
```

---

## Part 5: Docker Deployment (Optional)

### Create Docker Configuration

**backend/Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY ./app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml (root directory):**
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: cipher_chat
      POSTGRES_USER: cipherchat_user
      POSTGRES_PASSWORD: your-secure-password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://cipherchat_user:your-secure-password@postgres:5432/cipher_chat
      REDIS_URL: redis://redis:6379
      JWT_SECRET: your-secret-key
    depends_on:
      - postgres
      - redis

volumes:
  postgres_data:
```

**Run with Docker:**
```bash
docker-compose up -d
```

---

## Part 6: Production Deployment

### Backend Deployment (AWS/GCP/Heroku)

1. **Use Gunicorn + Nginx:**
   ```bash
   pip install gunicorn
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Use managed services:**
   - AWS: ECS + RDS + ElastiCache
   - Google Cloud: Cloud Run + Cloud SQL + Memorystore
   - Heroku: Buildpack for Python

### Frontend Deployment

1. **Build for Web:**
   ```bash
   flutter build web --release
   ```

2. **Deploy to:**
   - Firebase Hosting
   - Netlify
   - Vercel
   - AWS S3 + CloudFront

### Database Replication

- PostgreSQL: Set up replication for high availability
- Redis: Use Redis Cluster or Sentinel

---

## Troubleshooting

### Backend Issues

**Database connection error:**
```
Error: cannot import name 'Sync' from 'sqlalchemy'
```
Solution: Ensure you're using async SQLAlchemy:
```bash
pip install sqlalchemy[asyncio]
```

**WebSocket connection refused:**
- Check if backend is running: `curl http://localhost:8000/health`
- Verify CORS origins in `.env`
- Check firewall settings

**JWT token expired:**
- Generate new token via login endpoint
- Increase JWT_EXPIRATION_HOURS in `.env`

### Frontend Issues

**Flutter doctor errors:**
```bash
flutter doctor -v  # For detailed diagnostics
```

**Build errors:**
```bash
flutter clean
flutter pub get
flutter pub run build_runner build --delete-conflicting-outputs
```

**WebSocket connection issues:**
- Check backend is accessible from frontend URL
- Verify URL format: `ws://` not `http://`
- Check browser console for errors (F12)

---

## Next Steps

1. **Implement remaining REST endpoints** for auth, user search, etc.
2. **Add push notifications** with Firebase Cloud Messaging
3. **Implement voice calls** with WebRTC
4. **Add media upload** with S3/GCS
5. **Set up comprehensive testing** (unit, integration, E2E)
6. **Configure CI/CD** with GitHub Actions or similar
7. **Set up monitoring** with New Relic/Sentry
8. **Implement analytics** with Google Analytics or Mixpanel

---

## Support & Resources

- **Flutter Documentation:** https://flutter.dev/docs
- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/
- **WebSocket Guide:** https://developer.mozilla.org/en-US/docs/Web/API/WebSocket
- **E2EE Best Practices:** https://owasp.org/www-community/controls/Encryption_of_sensitive_data_in_transit

---

**Congratulations! CipherChat is now set up and ready for development!** 🎉
