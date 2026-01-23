"""
게시글 스키마
- 게시글 생성, 수정, 조회
- 비회원 글 (비밀번호)
"""

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    """회원 게시글 생성 요청"""
    board_id: str
    title: str = Field(..., min_length=1, max_length=200)
    content: str | None = None
    is_secret: bool = False
    is_pinned: bool = False
    extra_data: dict[str, Any] = Field(default_factory=dict)


class GuestPostCreate(BaseModel):
    """비회원 게시글 생성 요청"""
    board_id: str
    title: str = Field(..., min_length=1, max_length=200)
    content: str | None = None
    guest_name: str = Field(..., min_length=1, max_length=20)
    guest_password: str = Field(..., min_length=4, max_length=20)
    is_secret: bool = False


class PostUpdate(BaseModel):
    """게시글 수정 요청"""
    title: str | None = Field(None, min_length=1, max_length=200)
    content: str | None = None
    is_secret: bool | None = None
    is_pinned: bool | None = None
    extra_data: dict[str, Any] | None = None


class PostResponse(BaseModel):
    """게시글 정보 응답"""
    id: str
    board_id: str
    author_id: str | None = None
    guest_name: str | None = None
    title: str
    content: str | None = None
    is_secret: bool
    is_pinned: bool
    view_count: int
    extra_data: dict[str, Any] | None = None
    sort_order: int
    created_at: datetime
    updated_at: datetime | None = None
    # 조인된 데이터
    boards: dict[str, Any] | None = None
    author: dict[str, Any] | None = None

    class Config:
        from_attributes = True


class PasswordVerify(BaseModel):
    """비회원 글 비밀번호 확인"""
    password: str = Field(..., min_length=1)


class PostListResponse(BaseModel):
    """게시글 목록 응답"""
    posts: list[PostResponse]
    total: int
