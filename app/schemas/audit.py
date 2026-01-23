"""
감사 로그 스키마
- 로그 조회, 필터링
"""

from datetime import datetime
from typing import Any
from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    """감사 로그 응답"""
    id: str
    user_id: str | None = None
    user_email: str | None = None
    action: str
    target_type: str
    target_id: str | None = None
    details: dict[str, Any] | None = None
    ip_address: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogFilter(BaseModel):
    """감사 로그 필터"""
    action: str | None = None
    target_type: str | None = None
    user_id: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None


class AuditLogCreate(BaseModel):
    """감사 로그 생성 (내부용)"""
    user_id: str | None = None
    user_email: str | None = None
    action: str
    target_type: str
    target_id: str | None = None
    details: dict[str, Any] | None = None
    ip_address: str | None = None
