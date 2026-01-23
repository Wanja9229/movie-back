"""
인증 라우터
- POST /api/auth/signup - 회원가입
- POST /api/auth/login - 로그인
- GET /api/auth/me - 현재 사용자 정보
"""

from fastapi import APIRouter, Depends, Request
from supabase import Client
from app.database import get_db, get_admin_db
from app.schemas.user import UserCreate, UserLogin, CurrentUser
from app.services.auth import AuthService
from app.services.audit import log_user_login
from app.utils.response import success_response, error_response, server_error_response
from app.utils.dependencies import get_current_user_required

router = APIRouter(prefix="/auth", tags=["인증"])


@router.post("/signup")
async def signup(
    user_data: UserCreate,
    db: Client = Depends(get_db),
    admin_db: Client = Depends(get_admin_db)
):
    """
    회원가입

    - email: 이메일
    - password: 비밀번호 (6자 이상)
    - name: 이름
    - nickname: 닉네임 (2~20자)
    """
    try:
        auth_service = AuthService(db, admin_db)
        result = await auth_service.signup(user_data)

        return success_response(
            data={
                "user": result["user"],
                "access_token": result["access_token"],
                "token_type": "bearer"
            },
            message="회원가입 성공",
            status_code=201
        )

    except ValueError as e:
        return error_response(str(e), 400)
    except Exception as e:
        return server_error_response(e)


@router.post("/login")
async def login(
    login_data: UserLogin,
    request: Request,
    db: Client = Depends(get_db),
    admin_db: Client = Depends(get_admin_db)
):
    """
    로그인

    - email: 이메일
    - password: 비밀번호
    """
    try:
        auth_service = AuthService(db, admin_db)
        result = await auth_service.login(login_data)

        # 로그인 감사 로그
        client_ip = request.client.host if request.client else None
        await log_user_login(
            db=db,
            user_id=result["user"]["id"],
            user_email=result["user"]["email"],
            ip_address=client_ip
        )

        return success_response(
            data={
                "user": result["user"],
                "access_token": result["access_token"],
                "token_type": "bearer"
            },
            message="로그인 성공"
        )

    except ValueError as e:
        return error_response(str(e), 401)
    except Exception as e:
        return server_error_response(e)


@router.get("/me")
async def get_me(
    current_user: CurrentUser = Depends(get_current_user_required),
    db: Client = Depends(get_db)
):
    """
    현재 로그인한 사용자 정보 조회
    - 인증 필수
    """
    try:
        # public.users에서 전체 정보 조회
        response = db.table("users").select("*").eq(
            "id", current_user.id
        ).single().execute()

        if not response.data:
            return error_response("사용자를 찾을 수 없습니다", 404)

        return success_response(data=response.data)

    except Exception as e:
        return server_error_response(e)
