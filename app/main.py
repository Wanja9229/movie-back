"""
FastAPI CMS Backend
- Next.js 프론트엔드를 위한 백엔드 API
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import get_settings
from app.routers import (
    auth_router,
    boards_router,
    posts_router,
    users_router,
    audit_logs_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    앱 시작/종료 시 실행되는 코드
    """
    # 시작 시
    print("🚀 CMS Backend Starting...")
    settings = get_settings()
    print(f"   Debug Mode: {settings.debug}")
    print(f"   CORS Origins: {settings.cors_origins}")
    yield
    # 종료 시
    print("👋 CMS Backend Shutting down...")


# FastAPI 앱 생성
app = FastAPI(
    title="CMS Backend API",
    description="B2B CMS 백엔드 API - Next.js 프론트엔드용",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 설정 로드
settings = get_settings()

# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 전역 예외 처리
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    처리되지 않은 예외 처리
    """
    print(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "서버 오류가 발생했습니다"
        }
    )


# 라우터 등록
app.include_router(auth_router, prefix="/api")
app.include_router(boards_router, prefix="/api")
app.include_router(posts_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(audit_logs_router, prefix="/api")


# 헬스 체크
@app.get("/health")
async def health_check():
    """
    서버 상태 확인
    """
    return {"status": "ok", "message": "CMS Backend is running"}


@app.get("/")
async def root():
    """
    루트 엔드포인트
    """
    return {
        "name": "CMS Backend API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
