"""
FastAPI 의존성
- JWT 인증
- 현재 사용자 조회
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from app.config import get_settings
from app.database import get_db
from app.schemas.user import CurrentUser, UserRole
from supabase import Client

# Bearer 토큰 인증 스킴
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Client = Depends(get_db)
) -> CurrentUser | None:
    """
    현재 로그인한 사용자 반환
    - 토큰이 없으면 None 반환 (비회원 허용 API용)
    - 토큰이 있으면 검증 후 사용자 정보 반환
    """
    if not credentials:
        return None

    settings = get_settings()
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        user_id: str = payload.get("sub")
        email: str = payload.get("email")
        role: int = payload.get("role", UserRole.MEMBER)

        if user_id is None:
            return None

        return CurrentUser(id=user_id, email=email, role=role)

    except JWTError:
        return None


async def get_current_user_required(
    current_user: CurrentUser | None = Depends(get_current_user)
) -> CurrentUser:
    """
    로그인 필수 API용
    - 로그인 안 되어 있으면 401 에러
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그인이 필요합니다",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user


async def get_current_admin(
    current_user: CurrentUser = Depends(get_current_user_required)
) -> CurrentUser:
    """
    관리자 권한 필수 API용
    - 관리자(role >= 50)가 아니면 403 에러
    """
    if current_user.role < UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="관리자 권한이 필요합니다"
        )
    return current_user


async def get_current_super_admin(
    current_user: CurrentUser = Depends(get_current_user_required)
) -> CurrentUser:
    """
    최고관리자 권한 필수 API용
    """
    if current_user.role < UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="최고관리자 권한이 필요합니다"
        )
    return current_user
