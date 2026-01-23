# CMS Backend API (FastAPI)

Next.js 프론트엔드를 위한 FastAPI 백엔드입니다.

## 기술 스택

- **FastAPI** - 고성능 Python 웹 프레임워크
- **Supabase** - PostgreSQL 데이터베이스 + 인증
- **Pydantic** - 데이터 검증
- **python-jose** - JWT 토큰 처리
- **bcrypt** - 비밀번호 해싱

## 빠른 시작

### 1. 가상환경 생성 및 활성화

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. 패키지 설치

```bash
pip install -r requirements.txt
```

### 3. 환경변수 설정

```bash
# .env.example을 복사해서 .env 파일 생성
cp .env.example .env

# .env 파일 열어서 Supabase 정보 입력
```

### 4. 서버 실행

```bash
# 개발 모드 (자동 리로드)
uvicorn app.main:app --reload --port 8000

# 또는
python -m app.main
```

### 5. API 문서 확인

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 엔드포인트

### 인증 (Auth)

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/auth/signup` | 회원가입 |
| POST | `/api/auth/login` | 로그인 |
| GET | `/api/auth/me` | 현재 사용자 정보 |

### 게시판 (Boards)

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/boards` | 게시판 목록 |
| POST | `/api/boards` | 게시판 생성 (관리자) |
| GET | `/api/boards/{id}` | 게시판 상세 |
| GET | `/api/boards/slug/{slug}` | slug로 게시판 조회 |
| PATCH | `/api/boards/{id}` | 게시판 수정 (관리자) |
| DELETE | `/api/boards/{id}` | 게시판 삭제 (관리자) |

### 게시글 (Posts)

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/posts?board_id=` | 게시글 목록 |
| POST | `/api/posts` | 게시글 생성 (회원) |
| POST | `/api/posts/guest` | 게시글 생성 (비회원) |
| GET | `/api/posts/{id}` | 게시글 상세 |
| PATCH | `/api/posts/{id}` | 게시글 수정 |
| DELETE | `/api/posts/{id}` | 게시글 삭제 |
| POST | `/api/posts/{id}/verify-password` | 비밀번호 확인 |
| POST | `/api/posts/{id}/view` | 조회수 증가 |

### 사용자 관리 (Users)

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/users` | 사용자 목록 (관리자) |
| GET | `/api/users/{id}` | 사용자 상세 (관리자) |
| PATCH | `/api/users/{id}/role` | 권한 변경 (관리자) |

### 감사 로그 (Audit Logs)

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/audit-logs` | 감사 로그 목록 (관리자) |
| GET | `/api/audit-logs/actions` | 액션 타입 목록 |
| GET | `/api/audit-logs/target-types` | 대상 타입 목록 |

## 폴더 구조

```
new-cms-back/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI 앱 엔트리포인트
│   ├── config.py        # 환경변수 설정
│   ├── database.py      # Supabase 클라이언트
│   ├── schemas/         # Pydantic 스키마 (요청/응답 모델)
│   │   ├── common.py    # 공통 스키마
│   │   ├── user.py      # 사용자 스키마
│   │   ├── board.py     # 게시판 스키마
│   │   ├── post.py      # 게시글 스키마
│   │   └── audit.py     # 감사 로그 스키마
│   ├── routers/         # API 라우터
│   │   ├── auth.py      # 인증 API
│   │   ├── boards.py    # 게시판 API
│   │   ├── posts.py     # 게시글 API
│   │   ├── users.py     # 사용자 관리 API
│   │   └── audit_logs.py # 감사 로그 API
│   ├── services/        # 비즈니스 로직
│   │   ├── auth.py      # 인증 서비스
│   │   └── audit.py     # 감사 로그 서비스
│   └── utils/           # 유틸리티
│       ├── password.py  # 비밀번호 해시
│       ├── response.py  # API 응답 헬퍼
│       ├── dependencies.py # FastAPI 의존성
│       └── sanitize.py  # XSS 방지
├── requirements.txt     # Python 패키지 목록
├── .env.example         # 환경변수 예시
└── README.md
```

## 응답 형식

모든 API는 통일된 응답 형식을 사용합니다:

### 성공 응답

```json
{
  "success": true,
  "message": "성공",
  "data": { ... }
}
```

### 에러 응답

```json
{
  "success": false,
  "message": "에러 메시지",
  "errors": [
    { "field": "email", "message": "이메일 형식이 올바르지 않습니다" }
  ]
}
```

## 인증

JWT Bearer 토큰을 사용합니다:

```
Authorization: Bearer <access_token>
```

## 권한 레벨

| 등급 | 값 | 설명 |
|------|-----|------|
| 방문자 | 0 | 비로그인 |
| 회원 | 1 | 일반 회원 |
| 관리자 | 50 | 관리자 |
| 최고관리자 | 100 | 최고관리자 |

## 프론트엔드 연동

Next.js 프론트엔드의 `.env.local`에 추가:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

기존 Supabase 직접 호출을 FastAPI 호출로 변경:

```typescript
// 기존 (Supabase 직접)
const { data } = await supabase.from('posts').select('*');

// 변경 후 (FastAPI)
const response = await fetch('/api/posts?board_id=xxx');
const { data } = await response.json();
```
