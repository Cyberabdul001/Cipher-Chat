# backend/app/core/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # App
    app_name: str = "CipherChat"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/cipher_chat"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # JWT
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    jwt_refresh_expiration_days: int = 7
    
    # CORS
    cors_origins: list = ["http://localhost:3000", "http://localhost:8080"]
    
    # WebSocket
    websocket_heartbeat_interval: int = 30  # seconds
    websocket_connection_timeout: int = 300  # seconds
    
    # File Upload
    max_file_size: int = 50 * 1024 * 1024  # 50 MB
    allowed_file_extensions: list = ["jpg", "jpeg", "png", "gif", "pdf", "doc", "docx", "txt"]
    upload_directory: str = "./uploads"
    
    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = "your-email@gmail.com"
    smtp_password: str = "your-app-password"
    
    # Security
    password_min_length: int = 8
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()
