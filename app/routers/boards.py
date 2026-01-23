"""
게시판 라우터
- GET /api/boards - 게시판 목록
- POST /api/boards - 게시판 생성 (관리자)
- GET /api/boards/{id} - 게시판 상세
- GET /api/boards/slug/{slug} - slug로 게시판 조회
- PATCH /api/boards/{id} - 게시판 수정 (관리자)
- DELETE /api/boards/{id} - 게시판 삭제 (관리자)
"""

from fastapi import APIRouter, Depends, Query
from supabase import Client
from app.database import get_db
from app.schemas.board import BoardCreate, BoardUpdate
from app.schemas.user import CurrentUser
from app.utils.response import success_response, error_response, server_error_response
from app.utils.dependencies import get_current_admin

router = APIRouter(prefix="/boards", tags=["게시판"])


@router.get("")
async def get_boards(
    include_inactive: bool = Query(False, description="비활성 게시판 포함 여부"),
    db: Client = Depends(get_db)
):
    """
    게시판 목록 조회
    """
    try:
        query = db.table("boards").select("*").order(
            "sort_order", desc=False
        ).order("created_at", desc=False)

        if not include_inactive:
            query = query.eq("is_active", True)

        response = query.execute()

        return success_response(data=response.data or [])

    except Exception as e:
        return server_error_response(e)


@router.post("")
async def create_board(
    board_data: BoardCreate,
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    게시판 생성 (관리자 전용)
    """
    try:
        # slug 중복 체크
        existing = db.table("boards").select("id").eq(
            "slug", board_data.slug
        ).execute()

        if existing.data:
            return error_response("이미 사용 중인 slug입니다", 400)

        # 게시판 생성
        response = db.table("boards").insert({
            "name": board_data.name,
            "slug": board_data.slug,
            "description": board_data.description,
            "settings": board_data.settings.model_dump(),
            "extra_fields": board_data.extra_fields,
            "sort_order": board_data.sort_order,
            "is_active": True
        }).execute()

        return success_response(
            data=response.data[0],
            message="게시판이 생성되었습니다",
            status_code=201
        )

    except Exception as e:
        return server_error_response(e)


@router.get("/slug/{slug}")
async def get_board_by_slug(
    slug: str,
    db: Client = Depends(get_db)
):
    """
    slug로 게시판 조회
    """
    try:
        response = db.table("boards").select("*").eq(
            "slug", slug
        ).single().execute()

        if not response.data:
            return error_response("게시판을 찾을 수 없습니다", 404)

        return success_response(data=response.data)

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("게시판을 찾을 수 없습니다", 404)
        return server_error_response(e)


@router.get("/{board_id}")
async def get_board(
    board_id: str,
    db: Client = Depends(get_db)
):
    """
    게시판 상세 조회
    """
    try:
        response = db.table("boards").select("*").eq(
            "id", board_id
        ).single().execute()

        if not response.data:
            return error_response("게시판을 찾을 수 없습니다", 404)

        return success_response(data=response.data)

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("게시판을 찾을 수 없습니다", 404)
        return server_error_response(e)


@router.patch("/{board_id}")
async def update_board(
    board_id: str,
    board_data: BoardUpdate,
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    게시판 수정 (관리자 전용)
    """
    try:
        # 수정할 데이터만 추출
        update_data = board_data.model_dump(exclude_unset=True)

        if not update_data:
            return error_response("수정할 데이터가 없습니다", 400)

        # settings가 있으면 dict로 변환
        if "settings" in update_data and update_data["settings"]:
            update_data["settings"] = update_data["settings"].model_dump() if hasattr(
                update_data["settings"], "model_dump"
            ) else update_data["settings"]

        # slug 중복 체크 (변경하는 경우)
        if "slug" in update_data:
            existing = db.table("boards").select("id").eq(
                "slug", update_data["slug"]
            ).neq("id", board_id).execute()

            if existing.data:
                return error_response("이미 사용 중인 slug입니다", 400)

        response = db.table("boards").update(
            update_data
        ).eq("id", board_id).execute()

        if not response.data:
            return error_response("게시판을 찾을 수 없습니다", 404)

        return success_response(
            data=response.data[0],
            message="게시판이 수정되었습니다"
        )

    except Exception as e:
        return server_error_response(e)


@router.delete("/{board_id}")
async def delete_board(
    board_id: str,
    hard: bool = Query(False, description="완전 삭제 여부"),
    current_user: CurrentUser = Depends(get_current_admin),
    db: Client = Depends(get_db)
):
    """
    게시판 삭제 (관리자 전용)
    - hard=false: 소프트 삭제 (is_active=false)
    - hard=true: 완전 삭제
    """
    try:
        if hard:
            # 완전 삭제
            db.table("boards").delete().eq("id", board_id).execute()
            message = "게시판이 완전 삭제되었습니다"
        else:
            # 소프트 삭제
            db.table("boards").update(
                {"is_active": False}
            ).eq("id", board_id).execute()
            message = "게시판이 비활성화되었습니다"

        return success_response(message=message)

    except Exception as e:
        return server_error_response(e)
