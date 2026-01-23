"""
사용자 스키마
- 회원가입, 로그인, 사용자 정보
"""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# 회원 등급 상수
class UserRole:
    GUEST = 0       # 방문자
    MEMBER = 1      # 일반 회원
    ADMIN = 50      # 관리자
    SUPER_ADMIN = 100  # 최고관리자


class UserCreate(BaseModel):
    """회원가입 요청"""
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    name: str = Field(..., min_length=1, max_length=50)
    nickname: str = Field(..., min_length=2, max_length=20)


class UserLogin(BaseModel):
    """로그인 요청"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """사용자 정보 응답"""
    id: str
    email: str
    name: str
    nickname: str
    role: int
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class UserRoleUpdate(BaseModel):
    """권한 변경 요청"""
    role: int = Field(..., ge=0, le=100)


class TokenResponse(BaseModel):
    """JWT 토큰 응답"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class CurrentUser(BaseModel):
    """현재 로그인한 사용자 (JWT에서 파싱)"""
    id: str
    email: str
    role: int = UserRole.MEMBER
