# Backend TODO

## 현재 상태: 기본 API 완료

### 완료된 API
- [x] 인증 (회원가입, 로그인, 현재 사용자)
- [x] 게시판 CRUD
- [x] 게시글 CRUD (회원/비회원)
- [x] 사용자 관리 (목록, 권한 변경)
- [x] 감사 로그

---

## 남은 작업

### 1순위: 보안
- [ ] Rate Limiting (Slowapi 또는 Redis)
- [ ] 토큰 갱신 API (`/api/auth/refresh`)
- [ ] 로그아웃 API (`/api/auth/logout`)

### 2순위: 추가 기능
- [ ] 댓글 API (`/api/comments`)
  - [ ] 댓글 목록 조회
  - [ ] 댓글 생성 (회원/비회원)
  - [ ] 댓글 수정/삭제
  - [ ] 대댓글

- [ ] 파일 첨부 API (`/api/files`)
  - [ ] 파일 업로드 (Supabase Storage)
  - [ ] 파일 다운로드
  - [ ] 이미지 리사이징

- [ ] 검색 API (`/api/search`)
  - [ ] 게시글 검색
  - [ ] 전체 검색

### 3순위: B2B 확장
- [ ] 엑셀 Export API (`/api/export`)
  - [ ] 게시글 내보내기
  - [ ] 사용자 목록 내보내기
  - [ ] 감사 로그 내보내기

- [ ] 엑셀 Import API (`/api/import`)
  - [ ] 게시글 일괄 등록

- [ ] 통계 API (`/api/stats`)
  - [ ] 게시글 통계
  - [ ] 사용자 통계
  - [ ] 방문자 통계

### 4순위: 고급 기능
- [ ] 멀티테넌시
  - [ ] 테넌트별 데이터 분리
  - [ ] 테넌트 설정 API

- [ ] 알림 시스템
  - [ ] 이메일 발송 API
  - [ ] WebSocket 실시간 알림

---

## 환경 설정

### 필수 환경변수
```env
SUPABASE_URL=
SUPABASE_KEY=
SUPABASE_SERVICE_ROLE_KEY=
JWT_SECRET_KEY=
```

### 선택 환경변수
```env
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=false
ALLOWED_ORIGINS=http://localhost:3000
```

---

## 배포 정보

- **플랫폼**: Render
- **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **API 문서**: `/docs` (Swagger UI)
