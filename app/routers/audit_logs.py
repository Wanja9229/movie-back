"""
감사 로그 라우터
- GET /api/audit-logs - 감사 로그 목록 (관리자)
"""

from datetime import datetime
from fastapi import APIRouter, Depends, Query
from supabase import Client
from app.database import get_db
from app.schemas.user import CurrentUser
from app.utils.response import success_response, server_error_response
from app.utils.dependencies import get_current_admin

router = APIRouter(prefix="/audit-logs", tags=["감사 로그"])


@router.get("")
async def get_audit_logs(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    action: str | None = Query(None, description="액션 필터 (CREATE, UPDATE, DELETE, LOGIN, ROLE_CHANGE)"),
    target_type: str | None = Query(None, description="대상 타입 필터 (USER, POST, BOARD)"),
    user_id: str | None = Query(None, description="사용자 ID 필터"),
    start_date: datetime | None = Query(None, description="시작일"),
    end_date: datetime | None = Query(None, description="종료일"),
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    감사 로그 목록 조회 (관리자 전용)
    """
    try:
        # 전체 개수 조회
        count_query = db.table("audit_logs").select("*", count="exact", head=True)

        if action:
            count_query = count_query.eq("action", action)
        if target_type:
            count_query = count_query.eq("target_type", target_type)
        if user_id:
            count_query = count_query.eq("user_id", user_id)
        if start_date:
            count_query = count_query.gte("created_at", start_date.isoformat())
        if end_date:
            count_query = count_query.lte("created_at", end_date.isoformat())

        count_response = count_query.execute()
        total = count_response.count or 0

        # 페이지네이션 계산
        offset = (page - 1) * limit

        # 로그 목록 조회
        query = db.table("audit_logs").select("*")

        if action:
            query = query.eq("action", action)
        if target_type:
            query = query.eq("target_type", target_type)
        if user_id:
            query = query.eq("user_id", user_id)
        if start_date:
            query = query.gte("created_at", start_date.isoformat())
        if end_date:
            query = query.lte("created_at", end_date.isoformat())

        response = query.order(
            "created_at", desc=True
        ).range(offset, offset + limit - 1).execute()

        return success_response(data={
            "logs": response.data or [],
            "total": total
        })

    except Exception as e:
        return server_error_response(e)


@router.get("/actions")
async def get_action_types(
    current_user: CurrentUser = Depends(get_current_admin)
):
    """
    감사 로그 액션 타입 목록
    """
    actions = [
        {"value": "CREATE", "label": "생성"},
        {"value": "UPDATE", "label": "수정"},
        {"value": "DELETE", "label": "삭제"},
        {"value": "LOGIN", "label": "로그인"},
        {"value": "LOGOUT", "label": "로그아웃"},
        {"value": "ROLE_CHANGE", "label": "권한 변경"},
    ]
    return success_response(data=actions)


@router.get("/target-types")
async def get_target_types(
    current_user: CurrentUser = Depends(get_current_admin)
):
    """
    감사 로그 대상 타입 목록
    """
    target_types = [
        {"value": "USER", "label": "사용자"},
        {"value": "POST", "label": "게시글"},
        {"value": "BOARD", "label": "게시판"},
        {"value": "COMMENT", "label": "댓글"},
    ]
    return success_response(data=target_types)
