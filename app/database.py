"""
Supabase 데이터베이스 클라이언트
- 일반 클라이언트 (RLS 적용)
- Admin 클라이언트 (RLS 우회)
"""

from supabase import create_client, Client
from functools import lru_cache
from app.config import get_settings


@lru_cache()
def get_supabase_client() -> Client:
    """
    일반 Supabase 클라이언트 반환
    - RLS(Row Level Security) 적용됨
    - 일반적인 데이터 조회/수정에 사용
    """
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_key)


@lru_cache()
def get_supabase_admin() -> Client:
    """
    Admin Supabase 클라이언트 반환
    - RLS 우회 (Service Role Key 사용)
    - 회원가입, 관리자 작업 등에 사용
    - 주의: 절대 클라이언트에 노출하면 안 됨!
    """
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_service_role_key)


def get_db() -> Client:
    """
    FastAPI Dependency로 사용할 DB 클라이언트
    """
    return get_supabase_client()


def get_admin_db() -> Client:
    """
    FastAPI Dependency로 사용할 Admin DB 클라이언트
    """
    return get_supabase_admin()
