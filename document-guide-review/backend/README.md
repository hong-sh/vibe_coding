# Document Guide Review Backend

보험 기초서류 표준 가이드 검토 시스템 백엔드 API입니다.

## 설치 및 실행

### 필수 요구사항
- Python 3.9+
- PostgreSQL
- Redis
- RabbitMQ

### 설치
```bash
pip install .
```

### 실행
```bash
uvicorn app.main:app --reload
```

### 테스트
```bash
pytest
```
