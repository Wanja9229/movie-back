"""
Pydantic Schemas
- API 요청/응답 데이터 검증
"""

from app.schemas.common import ApiResponse, PaginatedResponse
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserRoleUpdate,
    TokenResponse,
)
from app.schemas.board import (
    BoardCreate,
    BoardUpdate,
    BoardResponse,
    BoardSettings,
)
from app.schemas.post import (
    PostCreate,
    PostUpdate,
    PostResponse,
    GuestPostCreate,
    PasswordVerify,
)
from app.schemas.audit import (
    AuditLogResponse,
    AuditLogFilter,
)

__all__ = [
    # Common
    "ApiResponse",
    "PaginatedResponse",
    # User
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserRoleUpdate",
    "TokenResponse",
    # Board
    "BoardCreate",
    "BoardUpdate",
    "BoardResponse",
    "BoardSettings",
    # Post
    "PostCreate",
    "PostUpdate",
    "PostResponse",
    "GuestPostCreate",
    "PasswordVerify",
    # Audit
    "AuditLogResponse",
    "AuditLogFilter",
]
