"""
게시판 스키마
- 게시판 생성, 수정, 조회
"""

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class BoardSettings(BaseModel):
    """게시판 설정"""
    allowSecret: bool = True      # 비밀글 허용
    allowComment: bool = True     # 댓글 허용
    allowGuest: bool = False      # 비회원 글쓰기 허용
    useCategory: bool = False     # 카테고리 사용


class BoardCreate(BaseModel):
    """게시판 생성 요청"""
    name: str = Field(..., min_length=1, max_length=50)
    slug: str = Field(..., min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: str | None = None
    settings: BoardSettings = Field(default_factory=BoardSettings)
    extra_fields: list[dict[str, Any]] = Field(default_factory=list)
    sort_order: int = 0


class BoardUpdate(BaseModel):
    """게시판 수정 요청"""
    name: str | None = Field(None, min_length=1, max_length=50)
    slug: str | None = Field(None, min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: str | None = None
    settings: BoardSettings | None = None
    extra_fields: list[dict[str, Any]] | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class BoardResponse(BaseModel):
    """게시판 정보 응답"""
    id: str
    name: str
    slug: str
    description: str | None = None
    settings: dict[str, Any]
    extra_fields: list[dict[str, Any]] | None = None
    sort_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True
