"""
감사 로그 서비스
- 로그 생성, 조회
"""

from typing import Any
from supabase import Client
from app.schemas.audit import AuditLogCreate, AuditLogFilter


class AuditAction:
    """감사 로그 액션 타입"""
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    ROLE_CHANGE = "ROLE_CHANGE"


class AuditTargetType:
    """감사 로그 대상 타입"""
    USER = "USER"
    POST = "POST"
    BOARD = "BOARD"
    COMMENT = "COMMENT"


class AuditService:
    def __init__(self, db: Client):
        self.db = db

    async def log(
        self,
        action: str,
        target_type: str,
        user_id: str | None = None,
        user_email: str | None = None,
        target_id: str | None = None,
        details: dict[str, Any] | None = None,
        ip_address: str | None = None
    ) -> None:
        """
        감사 로그 기록

        Args:
            action: 액션 타입
            target_type: 대상 타입
            user_id: 수행한 사용자 ID
            user_email: 수행한 사용자 이메일
            target_id: 대상 ID
            details: 추가 상세 정보
            ip_address: IP 주소
        """
        try:
            self.db.table("audit_logs").insert({
                "user_id": user_id,
                "user_email": user_email,
                "action": action,
                "target_type": target_type,
                "target_id": target_id,
                "details": details,
                "ip_address": ip_address
            }).execute()
        except Exception as e:
            # 로그 기록 실패해도 메인 흐름에 영향 없도록
            print(f"Audit log error: {e}")

    async def get_logs(
        self,
        filters: AuditLogFilter | None = None,
        page: int = 1,
        limit: int = 50
    ) -> dict:
        """
        감사 로그 조회

        Args:
            filters: 필터 조건
            page: 페이지 번호
            limit: 페이지당 개수

        Returns:
            로그 목록과 전체 개수
        """
        query = self.db.table("audit_logs").select("*", count="exact")

        # 필터 적용
        if filters:
            if filters.action:
                query = query.eq("action", filters.action)
            if filters.target_type:
                query = query.eq("target_type", filters.target_type)
            if filters.user_id:
                query = query.eq("user_id", filters.user_id)
            if filters.start_date:
                query = query.gte("created_at", filters.start_date.isoformat())
            if filters.end_date:
                query = query.lte("created_at", filters.end_date.isoformat())

        # 정렬 및 페이지네이션
        offset = (page - 1) * limit
        query = query.order("created_at", desc=True).range(offset, offset + limit - 1)

        response = query.execute()

        return {
            "logs": response.data or [],
            "total": response.count or 0
        }


# 편의 함수들
async def log_post_create(
    db: Client,
    user_id: str | None,
    user_email: str | None,
    post_id: str,
    details: dict[str, Any] | None = None,
    ip_address: str | None = None
) -> None:
    """게시글 생성 로그"""
    service = AuditService(db)
    await service.log(
        action=AuditAction.CREATE,
        target_type=AuditTargetType.POST,
        user_id=user_id,
        user_email=user_email,
        target_id=post_id,
        details=details,
        ip_address=ip_address
    )


async def log_user_login(
    db: Client,
    user_id: str,
    user_email: str,
    ip_address: str | None = None
) -> None:
    """로그인 로그"""
    service = AuditService(db)
    await service.log(
        action=AuditAction.LOGIN,
        target_type=AuditTargetType.USER,
        user_id=user_id,
        user_email=user_email,
        target_id=user_id,
        ip_address=ip_address
    )


async def log_role_change(
    db: Client,
    admin_id: str,
    admin_email: str,
    target_user_id: str,
    old_role: int,
    new_role: int,
    ip_address: str | None = None
) -> None:
    """권한 변경 로그"""
    service = AuditService(db)
    await service.log(
        action=AuditAction.ROLE_CHANGE,
        target_type=AuditTargetType.USER,
        user_id=admin_id,
        user_email=admin_email,
        target_id=target_user_id,
        details={"old_role": old_role, "new_role": new_role},
        ip_address=ip_address
    )
