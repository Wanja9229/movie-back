"""
게시글 라우터
- GET /api/posts - 게시글 목록
- POST /api/posts - 게시글 생성 (회원)
- POST /api/posts/guest - 게시글 생성 (비회원)
- GET /api/posts/{id} - 게시글 상세
- PATCH /api/posts/{id} - 게시글 수정
- DELETE /api/posts/{id} - 게시글 삭제
- POST /api/posts/{id}/verify-password - 비회원 글 비밀번호 확인
- POST /api/posts/{id}/view - 조회수 증가
"""

from fastapi import APIRouter, Depends, Query, Request
from supabase import Client
from app.database import get_db
from app.schemas.post import PostCreate, PostUpdate, GuestPostCreate, PasswordVerify
from app.schemas.user import CurrentUser
from app.services.audit import log_post_create
from app.utils.response import success_response, error_response, server_error_response
from app.utils.dependencies import get_current_user, get_current_user_required
from app.utils.password import hash_password, verify_password
from app.utils.sanitize import sanitize_html

router = APIRouter(prefix="/posts", tags=["게시글"])


@router.get("")
async def get_posts(
    board_id: str = Query(..., description="게시판 ID"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    order_by: str = Query("created_at", description="정렬 기준"),
    order_dir: str = Query("desc", description="정렬 방향 (asc/desc)"),
    db: Client = Depends(get_db)
):
    """
    게시글 목록 조회
    """
    try:
        # 전체 개수 조회
        count_response = db.table("posts").select(
            "*", count="exact", head=True
        ).eq("board_id", board_id).execute()
        total = count_response.count or 0

        # 페이지네이션 계산
        offset = (page - 1) * limit

        # 게시글 목록 조회
        query = db.table("posts").select("*").eq("board_id", board_id)

        # 상단 고정 먼저, 그 다음 정렬
        query = query.order("is_pinned", desc=True)

        if order_dir == "asc":
            query = query.order(order_by, desc=False)
        else:
            query = query.order(order_by, desc=True)

        response = query.range(offset, offset + limit - 1).execute()

        return success_response(data={
            "posts": response.data or [],
            "total": total
        })

    except Exception as e:
        return server_error_response(e)


@router.post("")
async def create_post(
    post_data: PostCreate,
    request: Request,
    current_user: CurrentUser = Depends(get_current_user_required),
    db: Client = Depends(get_db)
):
    """
    게시글 생성 (회원용)
    - 인증 필수
    """
    try:
        # XSS 방지
        sanitized_title = sanitize_html(post_data.title)
        sanitized_content = sanitize_html(post_data.content) if post_data.content else None

        response = db.table("posts").insert({
            "board_id": post_data.board_id,
            "author_id": current_user.id,
            "title": sanitized_title,
            "content": sanitized_content,
            "is_secret": post_data.is_secret,
            "is_pinned": post_data.is_pinned,
            "extra_data": post_data.extra_data,
            "view_count": 0
        }).execute()

        post = response.data[0]

        # 감사 로그
        client_ip = request.client.host if request.client else None
        await log_post_create(
            db=db,
            user_id=current_user.id,
            user_email=current_user.email,
            post_id=post["id"],
            details={"title": sanitized_title, "board_id": post_data.board_id},
            ip_address=client_ip
        )

        return success_response(
            data=post,
            message="게시글이 생성되었습니다",
            status_code=201
        )

    except Exception as e:
        return server_error_response(e)


@router.post("/guest")
async def create_guest_post(
    post_data: GuestPostCreate,
    request: Request,
    db: Client = Depends(get_db)
):
    """
    게시글 생성 (비회원용)
    - 비밀번호를 bcrypt로 해시하여 저장
    """
    try:
        # 비밀번호 해시
        hashed_password = hash_password(post_data.guest_password)

        # XSS 방지
        sanitized_title = sanitize_html(post_data.title)
        sanitized_content = sanitize_html(post_data.content) if post_data.content else None

        response = db.table("posts").insert({
            "board_id": post_data.board_id,
            "author_id": None,
            "guest_name": post_data.guest_name,
            "guest_password": hashed_password,
            "title": sanitized_title,
            "content": sanitized_content,
            "is_secret": post_data.is_secret,
            "is_pinned": False,
            "view_count": 0
        }).execute()

        post = response.data[0]

        # 감사 로그
        client_ip = request.client.host if request.client else None
        await log_post_create(
            db=db,
            user_id=None,
            user_email=post_data.guest_name,
            post_id=post["id"],
            details={
                "title": sanitized_title,
                "board_id": post_data.board_id,
                "guest_name": post_data.guest_name
            },
            ip_address=client_ip
        )

        return success_response(
            data=post,
            message="게시글이 생성되었습니다",
            status_code=201
        )

    except Exception as e:
        return server_error_response(e)


@router.get("/{post_id}")
async def get_post(
    post_id: str,
    db: Client = Depends(get_db)
):
    """
    게시글 상세 조회
    """
    try:
        response = db.table("posts").select(
            "*, boards(name, slug)"
        ).eq("id", post_id).single().execute()

        if not response.data:
            return error_response("게시글을 찾을 수 없습니다", 404)

        return success_response(data=response.data)

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("게시글을 찾을 수 없습니다", 404)
        return server_error_response(e)


@router.patch("/{post_id}")
async def update_post(
    post_id: str,
    post_data: PostUpdate,
    current_user: CurrentUser | None = Depends(get_current_user),
    db: Client = Depends(get_db)
):
    """
    게시글 수정
    - 본인 글 또는 관리자만 수정 가능
    """
    try:
        # 기존 게시글 조회
        existing = db.table("posts").select("*").eq(
            "id", post_id
        ).single().execute()

        if not existing.data:
            return error_response("게시글을 찾을 수 없습니다", 404)

        post = existing.data

        # 권한 체크
        if current_user:
            # 로그인 사용자: 본인 글 또는 관리자
            is_owner = post.get("author_id") == current_user.id
            is_admin = current_user.role >= 50

            if not is_owner and not is_admin:
                return error_response("수정 권한이 없습니다", 403)
        else:
            # 비로그인: 비회원 글만 가능 (별도 비밀번호 확인 필요)
            if post.get("author_id"):
                return error_response("로그인이 필요합니다", 401)

        # 수정할 데이터만 추출
        update_data = post_data.model_dump(exclude_unset=True)

        if not update_data:
            return error_response("수정할 데이터가 없습니다", 400)

        # XSS 방지
        if "title" in update_data:
            update_data["title"] = sanitize_html(update_data["title"])
        if "content" in update_data:
            update_data["content"] = sanitize_html(update_data["content"])

        response = db.table("posts").update(
            update_data
        ).eq("id", post_id).execute()

        return success_response(
            data=response.data[0],
            message="게시글이 수정되었습니다"
        )

    except Exception as e:
        return server_error_response(e)


@router.delete("/{post_id}")
async def delete_post(
    post_id: str,
    current_user: CurrentUser | None = Depends(get_current_user),
    db: Client = Depends(get_db)
):
    """
    게시글 삭제
    - 본인 글 또는 관리자만 삭제 가능
    """
    try:
        # 기존 게시글 조회
        existing = db.table("posts").select("*").eq(
            "id", post_id
        ).single().execute()

        if not existing.data:
            return error_response("게시글을 찾을 수 없습니다", 404)

        post = existing.data

        # 권한 체크
        if current_user:
            is_owner = post.get("author_id") == current_user.id
            is_admin = current_user.role >= 50

            if not is_owner and not is_admin:
                return error_response("삭제 권한이 없습니다", 403)
        else:
            if post.get("author_id"):
                return error_response("로그인이 필요합니다", 401)

        db.table("posts").delete().eq("id", post_id).execute()

        return success_response(message="게시글이 삭제되었습니다")

    except Exception as e:
        return server_error_response(e)


@router.post("/{post_id}/verify-password")
async def verify_post_password(
    post_id: str,
    password_data: PasswordVerify,
    db: Client = Depends(get_db)
):
    """
    비회원 글 비밀번호 확인
    """
    try:
        response = db.table("posts").select(
            "guest_password"
        ).eq("id", post_id).single().execute()

        if not response.data:
            return error_response("게시글을 찾을 수 없습니다", 404)

        stored_password = response.data.get("guest_password")

        if not stored_password:
            return error_response("비회원 글이 아닙니다", 400)

        # bcrypt 검증
        if verify_password(password_data.password, stored_password):
            return success_response(message="비밀번호가 확인되었습니다")
        else:
            return error_response("비밀번호가 일치하지 않습니다", 401)

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("게시글을 찾을 수 없습니다", 404)
        return server_error_response(e)


@router.post("/{post_id}/view")
async def increment_view_count(
    post_id: str,
    db: Client = Depends(get_db)
):
    """
    조회수 증가
    """
    try:
        # 현재 조회수 조회
        response = db.table("posts").select(
            "view_count"
        ).eq("id", post_id).single().execute()

        if not response.data:
            return error_response("게시글을 찾을 수 없습니다", 404)

        current_count = response.data.get("view_count", 0)

        # 조회수 증가
        db.table("posts").update({
            "view_count": current_count + 1
        }).eq("id", post_id).execute()

        return success_response(data={"view_count": current_count + 1})

    except Exception as e:
        if "PGRST116" in str(e):
            return error_response("게시글을 찾을 수 없습니다", 404)
        return server_error_response(e)
