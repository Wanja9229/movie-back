"""
사용자 라우터
- GET /api/users - 사용자 목록 (관리자)
- GET /api/users/{id} - 사용자 상세 (관리자)
- PATCH /api/users/{id}/role - 권한 변경 (관리자)
"""

from fastapi import APIRouter, Depends, Query, Request
from supabase import Client
from app.database import get_db
from app.schemas.user import CurrentUser, UserRoleUpdate, UserRole
from app.services.audit import log_role_change
from app.utils.response import success_response, error_response, server_error_response
from app.utils.dependencies import get_current_admin

router = APIRouter(prefix="/users", tags=["사용자 관리"])


@router.get("")
async def get_users(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, description="이메일 또는 닉네임 검색"),
    role: int | None = Query(None, description="권한 필터"),
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    사용자 목록 조회 (관리자 전용)
    """
    try:
        # 전체 개수 조회
        count_query = db.table("users").select("*", count="exact", head=True)

        if search:
            count_query = count_query.or_(
                f"email.ilike.%{search}%,nickname.ilike.%{search}%"
            )
        if role is not None:
            count_query = count_query.eq("role", role)

        count_response = count_query.execute()
        total = count_response.count or 0

        # 페이지네이션 계산
        offset = (page - 1) * limit

        # 사용자 목록 조회
        query = db.table("users").select("*")

        if search:
            query = query.or_(
                f"email.ilike.%{search}%,nickname.ilike.%{search}%"
            )
        if role is not None:
            query = query.eq("role", role)

        response = query.order(
            "created_at", desc=True
        ).range(offset, offset + limit - 1).execute()

        return success_response(data={
            "users": response.data or [],
            "total": total
        })

    except Exception as e:
        return server_error_response(e)


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    사용자 상세 조회 (관리자 전용)
    """
    try:
        response = db.table("users").select("*").eq(
            "id", user_id
        ).single().execute()

        if not response.data:
            return error_response("사용자를 찾을 수 없습니다", 404)

        return success_response(data=response.data)

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("사용자를 찾을 수 없습니다", 404)
        return server_error_response(e)


@router.patch("/{user_id}/role")
async def update_user_role(
    user_id: str,
    role_data: UserRoleUpdate,
    request: Request,
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    사용자 권한 변경 (관리자 전용)

    권한 레벨:
    - 0: 방문자
    - 1: 일반 회원
    - 50: 관리자
    - 100: 최고관리자
    """
    try:
        # 기존 사용자 조회
        existing = db.table("users").select("*").eq(
            "id", user_id
        ).single().execute()

        if not existing.data:
            return error_response("사용자를 찾을 수 없습니다", 404)

        old_role = existing.data.get("role", 1)

        # 자기 자신의 권한은 변경 불가
        if user_id == current_user.id:
            return error_response("자신의 권한은 변경할 수 없습니다", 400)

        # 최고관리자 권한은 최고관리자만 부여/회수 가능
        if role_data.role >= UserRole.SUPER_ADMIN or old_role >= UserRole.SUPER_ADMIN:
            if current_user.role < UserRole.SUPER_ADMIN:
                return error_response("최고관리자 권한이 필요합니다", 403)

        # 권한 변경
        response = db.table("users").update({
            "role": role_data.role
        }).eq("id", user_id).execute()

        # 감사 로그
        client_ip = request.client.host if request.client else None
        await log_role_change(
            db=db,
            admin_id=current_user.id,
            admin_email=current_user.email,
            target_user_id=user_id,
            old_role=old_role,
            new_role=role_data.role,
            ip_address=client_ip
        )

        return success_response(
            data=response.data[0],
            message="권한이 변경되었습니다"
        )

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("사용자를 찾을 수 없습니다", 404)
        return server_error_response(e)
