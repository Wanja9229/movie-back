"""
API 라우터 모듈
"""

from app.routers.auth import router as auth_router
from app.routers.boards import router as boards_router
from app.routers.posts import router as posts_router
from app.routers.users import router as users_router
from app.routers.audit_logs import router as audit_logs_router

__all__ = [
    "auth_router",
    "boards_router",
    "posts_router",
    "users_router",
    "audit_logs_router",
]
