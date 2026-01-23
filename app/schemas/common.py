"""
공통 스키마
- API 응답 형식
- 페이지네이션
"""

from typing import Generic, TypeVar, Any
from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """
    통일된 API 응답 형식
    - Next.js 프론트엔드와 동일한 형식 유지
    """
    success: bool
    message: str
    data: T | None = None
    errors: list[dict[str, str]] | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    """
    페이지네이션 응답
    """
    items: list[T]
    total: int
    page: int
    limit: int
    total_pages: int


class PaginationParams(BaseModel):
    """
    페이지네이션 파라미터
    """
    page: int = 1
    limit: int = 20
    order_by: str = "created_at"
    order_dir: str = "desc"
