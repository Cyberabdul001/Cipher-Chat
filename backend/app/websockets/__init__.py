# backend/app/websockets/__init__.py
from .connection_manager import ConnectionManager, manager

__all__ = ["ConnectionManager", "manager"]
