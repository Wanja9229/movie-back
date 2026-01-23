"""
API 응답 유틸리티
- 통일된 응답 형식 제공
- Next.js 프론트엔드와 동일한 형식
"""

from typing import Any
from fastapi.responses import JSONResponse


def success_response(
    data: Any = None,
    message: str = "성공",
    status_code: int = 200
) -> JSONResponse:
    """
    성공 응답 생성

    Args:
        data: 응답 데이터
        message: 성공 메시지
        status_code: HTTP 상태 코드
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "success": True,
            "message": message,
            "data": data
        }
    )


def error_response(
    message: str,
    status_code: int = 400,
    errors: list[dict[str, str]] | None = None
) -> JSONResponse:
    """
    에러 응답 생성

    Args:
        message: 에러 메시지
        status_code: HTTP 상태 코드
        errors: 상세 에러 목록
    """
    content = {
        "success": False,
        "message": message
    }
    if errors:
        content["errors"] = errors

    return JSONResponse(
        status_code=status_code,
        content=content
    )


def server_error_response(
    error: Exception | None = None,
    message: str = "서버 오류가 발생했습니다"
) -> JSONResponse:
    """
    서버 에러 응답 생성
    """
    if error:
        print(f"Server Error: {error}")

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": message
        }
    )


def unauthorized_response(message: str = "로그인이 필요합니다") -> JSONResponse:
    """인증 필요 에러"""
    return error_response(message, 401)


def forbidden_response(message: str = "권한이 없습니다") -> JSONResponse:
    """권한 없음 에러"""
    return error_response(message, 403)


def not_found_response(message: str = "요청한 리소스를 찾을 수 없습니다") -> JSONResponse:
    """리소스 없음 에러"""
    return error_response(message, 404)
