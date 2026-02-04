# DocumentGuideReview

보험 기초서류(약관, 별지 등)의 표준 가이드 준수 여부를 자동으로 확인하고, 규칙 추출이 용이하도록 문서를 변환하는 시스템입니다.

## 시스템 개요

- **문서 업로드**: PDF/Word 형식의 대용량 문서(1000페이지 이상) 지원
- **자동 검토**: 4가지 유형의 표준 가이드 규칙 자동 적용
  - 패턴 준수 검토
  - 표현 방식 검토
  - 표준코드 매핑 검토
  - 금지 표현 검토
- **결과 시각화**: 위반 사항 하이라이팅 및 수정 제안
- **문서 변환**: 검토 완료 문서의 자동 변환

## 기술 스택

| 구분 | 기술 |
|------|------|
| Backend | FastAPI (Python 3.11+) |
| Frontend | React.js |
| Database | PostgreSQL |
| VectorDB | OpenSearch |
| Message Queue | RabbitMQ |
| Cache | Redis |
| AI/ML | Pororo (NER), bge-m3 (Embedding), GPT-OSS-120B (LLM) |

## 빠른 시작

### 1. 사전 요구사항

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Node.js 20+ (프론트엔드)

### 2. 백엔드 설정

```bash
cd backend

# uv로 의존성 설치
uv sync

# 환경 변수 설정
cp .env.example .env
# .env 파일을 수정하여 실제 값 입력

# 데이터베이스 마이그레이션
uv run alembic upgrade head

# 개발 서버 실행
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 프론트엔드 설정

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

### 4. API 문서

개발 환경에서 다음 URL로 API 문서에 접근할 수 있습니다:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 프로젝트 구조

```
document-guide-review/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API 엔드포인트
│   │   ├── core/            # 설정, 보안
│   │   ├── models/          # DB 모델
│   │   ├── schemas/         # Pydantic 스키마
│   │   ├── services/        # 비즈니스 로직
│   │   └── main.py          # FastAPI 앱
│   ├── tests/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   └── package.json
└── README.md
```

## API 엔드포인트

### 문서 관리
- `POST /api/v1/documents/upload` - 문서 업로드
- `GET /api/v1/documents/{id}/status` - 진행 상태 조회
- `GET /api/v1/documents/{id}/markdown` - Markdown 조회
- `GET /api/v1/documents/{id}/download` - 변환 문서 다운로드

### 검토 결과
- `GET /api/v1/documents/{id}/review-results` - 검토 결과 조회
- `POST /api/v1/documents/{id}/review-results/decide` - 결정 제출

### 가이드 관리
- `GET /api/v1/guides` - 가이드 목록
- `POST /api/v1/guides` - 가이드 추가
- `PUT /api/v1/guides/{id}` - 가이드 수정
- `DELETE /api/v1/guides/{id}` - 가이드 삭제

### 사용자
- `POST /api/v1/users/login` - 로그인
- `POST /api/v1/users/register` - 회원가입
- `GET /api/v1/users/me` - 내 정보 조회

## 라이선스

Internal use only.
