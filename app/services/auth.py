"""
인증 서비스
- 회원가입, 로그인, JWT 생성
"""

from datetime import datetime, timedelta, timezone
from jose import jwt
from supabase import Client
from app.config import get_settings
from app.schemas.user import UserCreate, UserLogin, UserResponse, UserRole
from app.utils.password import hash_password, verify_password


class AuthService:
    def __init__(self, db: Client, admin_db: Client):
        self.db = db
        self.admin_db = admin_db
        self.settings = get_settings()

    def create_access_token(self, user_id: str, email: str, role: int) -> str:
        """
        JWT 액세스 토큰 생성

        Args:
            user_id: 사용자 ID
            email: 이메일
            role: 권한 레벨

        Returns:
            JWT 토큰 문자열
        """
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=self.settings.jwt_access_token_expire_minutes
        )
        to_encode = {
            "sub": user_id,
            "email": email,
            "role": role,
            "exp": expire
        }
        return jwt.encode(
            to_encode,
            self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm
        )

    async def signup(self, user_data: UserCreate) -> dict:
        """
        회원가입

        Args:
            user_data: 회원가입 정보

        Returns:
            생성된 사용자 정보와 토큰

        Raises:
            ValueError: 이미 존재하는 이메일
        """
        # 1. Supabase Auth에 사용자 등록 (Admin API 사용)
        try:
            auth_response = self.admin_db.auth.admin.create_user({
                "email": user_data.email,
                "password": user_data.password,
                "email_confirm": True  # 이메일 인증 건너뛰기
            })
        except Exception as e:
            if "already" in str(e).lower():
                raise ValueError("이미 사용 중인 이메일입니다")
            raise e

        user_id = auth_response.user.id

        # 2. public.users 테이블에 추가 정보 저장
        try:
            user_insert = self.admin_db.table("users").insert({
                "id": user_id,
                "email": user_data.email,
                "name": user_data.name,
                "nickname": user_data.nickname,
                "role": UserRole.MEMBER
            }).execute()

            user = user_insert.data[0]

        except Exception as e:
            # 실패 시 auth.users에서도 삭제 (롤백)
            self.admin_db.auth.admin.delete_user(user_id)
            raise e

        # 3. JWT 토큰 생성
        access_token = self.create_access_token(
            user_id=user["id"],
            email=user["email"],
            role=user["role"]
        )

        return {
            "user": user,
            "access_token": access_token
        }

    async def login(self, login_data: UserLogin) -> dict:
        """
        로그인

        Args:
            login_data: 로그인 정보

        Returns:
            사용자 정보와 토큰

        Raises:
            ValueError: 잘못된 이메일/비밀번호
        """
        # Supabase Auth로 로그인
        try:
            auth_response = self.db.auth.sign_in_with_password({
                "email": login_data.email,
                "password": login_data.password
            })
        except Exception:
            raise ValueError("이메일 또는 비밀번호가 올바르지 않습니다")

        if not auth_response.user:
            raise ValueError("이메일 또는 비밀번호가 올바르지 않습니다")

        # public.users에서 추가 정보 조회
        user_response = self.db.table("users").select("*").eq(
            "id", auth_response.user.id
        ).single().execute()

        user = user_response.data

        # JWT 토큰 생성
        access_token = self.create_access_token(
            user_id=user["id"],
            email=user["email"],
            role=user["role"]
        )

        return {
            "user": user,
            "access_token": access_token
        }

    async def get_user_by_id(self, user_id: str) -> dict | None:
        """
        ID로 사용자 조회

        Args:
            user_id: 사용자 UUID

        Returns:
            사용자 정보 또는 None
        """
        try:
            response = self.db.table("users").select("*").eq(
                "id", user_id
            ).single().execute()
            return response.data
        except Exception:
            return None
