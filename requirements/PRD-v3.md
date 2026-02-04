# Product Requirements Document: DocumentGuideReivew
**Project Name:** DocumentGuideReivew
**Date:** 2026-02-02
**Version:** 1.0
**Based on:** BRD v1.0

## 1. Product Overview
### 1.1. Product Vision
보험 기초서류(약관, 별지 등) 초안 작성 시 표준 가이드 준수 여부를 자동으로 확인하고, 규칙 추출이 용이하도록 문서를 변환하는 서비스를 제공하여, 보험 상품 개발부터 계약 및 보상 시스템 연동까지의 업무를 자동화하고 효율성을 극대화합니다.

### 1.2. Product Goals
- 보험 기초서류의 표준 가이드 준수 검토 프로세스 자동화
- 보험 계약 및 보상 시스템 연동을 위한 문서 자동 변환 및 규칙 추출 용이성 확보
- 보험 상품 개발부터 시스템 연동까지의 전체 업무 프로세스 효율성 증대
- 데이터 일관성 및 정확성 확보, 내부 컴플라이언스 역량 강화

### 1.3. Target Audience
- **보험 상품 개발자/기획자:** 기초서류 작성 및 검토의 주요 사용자. 표준 가이드 준수 여부 확인 및 효율적인 문서 작성을 목표로 함.
- **IT 시스템 연동 담당자:** 보험 계약 및 보상 시스템과의 데이터 연동을 담당하는 사용자. 규칙 추출의 용이성 및 자동 변환 기능 활용.
- **관리자:** 표준 가이드의 규칙 관리 담당.

### 1.4. Key Success Criteria
- 기초서류 검토 시간 30% 단축
- 표준 가이드 위반율 50% 감소
- 자동 추출 규칙의 정확도 95% 이상
- 시스템 연동 자동화율 90% 이상

## 2. Technical Architecture
### 2.1. System Architecture Diagram (describe in text)
DocumentGuideReivew 시스템은 클라이언트-서버 아키텍처를 기반으로 하며, 프론트엔드, 백엔드, 문서 저장소, 표준 가이드 관리 모듈, 그리고 외부 연동 모듈로 구성됩니다.

- **클라이언트 (Frontend):** 웹 기반 UI를 통해 사용자 인터페이스를 제공하며, 문서 업로드, 검토 결과 확인, 표준 가이드 관리 등의 기능을 담당합니다.
- **API 게이트웨이:** 클라이언트의 모든 요청을 백엔드 서비스로 라우팅하며, 인증/인가, 로깅, 트래픽 관리 등을 수행합니다.
- **백엔드 서비스:**
    - **문서 처리 서비스:** 업로드된 문서를 파싱하고 Markdown으로 변환합니다.
    - **가이드 검토 서비스:** Markdown 데이터에 대해 표준 가이드 규칙을 적용하여 위반 사항을 식별합니다. NER, Embedding, LLM 모듈을 활용합니다.
    - **문서 변환 서비스:** 검토 완료된 Markdown 데이터를 원본 형식(PDF/Word)으로 변환합니다.
    - **표준 가이드 관리 서비스:** 표준 가이드 규칙(정규식, 패턴, 금지 표현 등)을 CRUD(Create, Read, Update, Delete) 관리합니다.
    - **결과 리포팅 서비스:** 검토 결과를 시각화하고 리포트를 생성합니다.
- **문서 저장소:** 업로드된 원본 문서, Markdown 변환 문서, 최종 변환된 문서 등을 저장합니다. (예: S3 compatible Object Storage)
- **데이터베이스:** 표준 가이드 규칙, 검토 결과 메타데이터, 사용자 정보, 권한 정보 등을 저장합니다. (예: 관계형 데이터베이스)
- **외부 연동 모듈:** '보험 계약, 보상 시스템과 연동을 위한 규칙 자동 추출 서비스'와의 API 연동을 담당합니다.
- **AI/ML 모듈:**
    - **Pororo (내부 라이브러리):** NER(Named Entity Recognition) 처리를 담당합니다.
    - **bge-m3 (외부 API):** Embedding 유사도 비교를 담당합니다.
    - **GPT-OSS-120B (외부 API):** LLM 기반 최종 판단 및 금지 표현 증강을 담당합니다.

### 2.2. Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| **Frontend** | React.js / Vue.js | 사용자 친화적인 UI 구현 및 빠른 개발 속도, 컴포넌트 기반 아키텍처 |
| **Backend** | FastAPI (Python) | 마이크로서비스 아키텍처 지원, 확장성, 안정성, AI/ML 라이브러리 연동 용이성 (Python) |
| **Document Processing** | docling (Python) | PDF/Word 문서 파싱 및 Markdown 변환을 위한 오픈소스 라이브러리 |
| **AI/ML (NER)** | Pororo (Python library) | 한국어 NER 처리의 높은 정확도 및 내부 라이브러리 활용 용이성 |
| **AI/ML (Embedding)** | bge-m3 (External API) | 다국어 지원 및 높은 임베딩 품질, 외부 API 형태로 활용하여 인프라 부담 경감 |
| **AI/ML (LLM)** | GPT-OSS-120B (External API via Langchain) | 복잡한 패턴 판단 및 금지 표현 증강에 활용, 외부 API 형태로 활용하여 인프라 부담 경감 |
| **Database** | PostgreSQL | 관계형 데이터 저장, ACID 준수, 확장성, 안정성 |
| **VectorDB** | OpenSearch | vector 형태 데이터 저장, 확장성, 안정성 |
| **Object Storage** | MinIO / AWS S3 | 대용량 문서 저장 및 관리, 확장성, 고가용성 |
| **Message Queue** | Apache Kafka / RabbitMQ | 비동기 처리, 외부 API 호출 병렬화 및 안정성 확보 |
| **Caching** | Redis | 외부 API 호출 결과 캐싱, 성능 향상, 부하 감소 |
| **Containerization** | Docker | 서비스 배포 및 환경 일관성 확보 |
| **Orchestration** | Kubernetes | 컨테이너화된 서비스의 배포, 확장, 관리 자동화 (향후 확장 고려) |
| **Monitoring** | Prometheus & Grafana | 시스템 및 서비스 성능 모니터링, 알림 |
| **Logging** | ELK Stack (Elasticsearch, Logstash, Kibana) | 중앙 집중식 로그 관리 및 분석 |

### 2.3. Component Breakdown
- **문서 업로드 모듈:** PDF/Word 문서 수신, 형식 검증, 문서 저장소 업로드, 초기 처리 상태 업데이트.
- **문서 파싱 및 변환 모듈:** docling을 사용하여 PDF/Word 문서를 Markdown 형식으로 파싱 및 변환. 이미지 제외, 텍스트만 처리.
- **표준 가이드 검토 엔진:**
    - **NER 모듈:** Pororo를 활용하여 문장 내 객체(질병명, 금액 등) 식별.
    - **패턴 준수 검토 모듈:** 정규식 및 Embedding 유사도 비교를 통해 사전 정의된 문장 패턴 준수 여부 검토. LLM으로 최종 판단.
    - **표현 방식 검토 모듈:** NER로 식별된 객체의 표준 표현 방식 준수 여부 검토.
    - **표준코드 준수 검토 모듈:** NER로 식별된 질병/수술/행위명-코드와 사전 정의된 매핑 테이블 유사도 비교 및 일치 여부 검토.
    - **금지 표현 검토 모듈:** LLM으로 증강된 금지 표현 목록과 Embedding 유사도 비교. LLM으로 최종 판단.
- **검토 결과 관리 모듈:** 위반 사항, 위치 정보, 제안 수정 사항, 검토 의견 등을 데이터베이스에 저장 및 조회.
- **문서 뷰어 모듈 (Frontend):** Markdown 데이터를 기반으로 원본 문서와 유사한 형태로 렌더링, 위반 문구 하이라이팅, 사이드바 검토 의견 표시.
- **표준 가이드 관리 모듈:** 관리자 페이지를 통해 표준 가이드 규칙(정규식, 패턴, 금지 표현 등) 추가, 수정, 삭제, 버전 관리.
- **문서 자동 변환 모듈:** 검토 완료된 Markdown 데이터를 다시 원본 형식(PDF/Word)으로 변환.
- **외부 연동 모듈:** '규칙 자동 추출 서비스'와의 API 연동 및 데이터 송수신.
- **인증/인가 모듈:** 사용자 로그인, 세션 관리, 역할 기반 접근 제어(RBAC) 구현.

### 2.4. Integration Points
- **규칙 자동 추출 서비스 API:** 변환된 문서를 전송하고 필요한 규칙 추출을 요청.
- **bge-m3 Embedding API:** Embedding 벡터 생성 및 유사도 비교.
- **GPT-OSS-120B LLM API (Langchain 경유):** 복잡한 문장/표현 판단 및 금지 표현 증강.
- **문서 저장소 (예: S3):** 문서 업로드 및 변환 결과 저장.

## 3. User Stories & Use Cases
### 3.1. User Personas
- **보험 상품 개발자 (Product Developer):**
    - 목표: 표준 가이드를 준수하는 기초서류를 신속하고 정확하게 작성 및 검토.
    - 기술 수준: 일반적인 웹 서비스 사용 가능.
    - 주요 니즈: 쉬운 문서 업로드, 명확한 검토 결과 시각화, 빠른 수정 제안 확인.
- **IT 시스템 연동 담당자 (IT Integrator):**
    - 목표: 기초서류 정보를 기반으로 보험 시스템 연동 자동화.
    - 기술 수준: API 연동 및 데이터 구조 이해.
    - 주요 니즈: 규칙 추출 서비스가 활용하기 쉬운 형태로 변환된 문서, 안정적인 연동.
- **관리자 (Administrator):**
    - 목표: 표준 가이드 규칙을 최신으로 유지하고 사용자 권한을 효율적으로 관리.
    - 기술 수준: 웹 기반 관리 도구 사용 가능.
    - 주요 니즈: 직관적인 가이드 규칙 관리 인터페이스.

### 3.2. User Stories
- **문서 업로드:**
    - As a [보험 상품 개발자], I want to [웹 기반 인터페이스를 통해 PDF 또는 Word 형식의 대용량 기초서류를 쉽게 업로드] so that [신속하게 검토를 요청할 수 있다]. (P0, Effort: Medium)
    - As a [보험 상품 개발자], I want to [업로드한 문서의 검토 진행 상태를 실시간으로 확인] so that [현재 상황을 파악하고 다음 단계를 계획할 수 있다]. (P0, Effort: Medium)
- **표준 가이드 적용 및 검토:**
    - As a [보험 상품 개발자], I want to [업로드된 문서에 대해 표준 가이드가 자동으로 적용되어 검토] so that [수동 검토에 필요한 시간과 노력을 절약할 수 있다]. (P0, Effort: High)
- **검토 결과 확인 및 수정:**
    - As a [보험 상품 개발자], I want to [검토 결과를 시각적으로 명확하게 확인] so that [어떤 부분이 표준 가이드에 위배되는지 직관적으로 이해하고 수정할 수 있다]. (P0, Effort: High)
    - As a [보험 상품 개발자], I want to [오류가 발견된 문서의 특정 위치로 바로 이동하여 수정 제안을 확인] so that [빠르게 수정 작업을 수행할 수 있다]. (P0, Effort: High)
    - As a [보험 상품 개발자], I want to [위반된 문구마다 가이드 준수대로 변환할 것인지 선택하거나 일괄 승인] so that [최종 변환 문서 내용을 직접 제어할 수 있다]. (P0, Effort: Medium)
- **문서 변환 및 연동:**
    - As a [보험 상품 개발자], I want to [검토 완료된 문서를 계약 및 보상 시스템 연동에 용이한 형태로 자동 변환] so that [수동 데이터 입력 없이 다음 단계로 데이터를 전달할 수 있다]. (P0, Effort: Medium)
    - As a [IT 시스템 연동 담당자], I want to [변환된 문서에서 규칙 자동 추출 서비스가 필요한 정보를 쉽게 추출] so that [시스템 연동 자동화 작업을 효율적으로 진행할 수 있다]. (P0, Effort: Low)
- **표준 가이드 관리:**
    - As a [관리자], I want to [웹 기반 관리자 페이지에서 표준 가이드의 규칙이나 패턴을 자유롭게 추가, 수정, 삭제] so that [변화하는 규제 및 내부 정책에 맞춰 시스템을 유연하게 운영할 수 있다]. (P0, Effort: High)
- **사용자 권한 관리:**
    - As a [관리자], I want to [사용자 그룹별로 문서 업로드, 검토 결과 확인, 표준 가이드 관리 등에 대한 접근 및 수정 권한을 설정] so that [시스템 보안을 강화하고 역할에 맞는 접근을 보장할 수 있다]. (P1, Effort: Medium)

### 3.3. Use Case Scenarios
**Use Case: 기초서류 자동 검토 및 수정**
1. **문서 업로드:** "새 문서 업로드" 버튼을 클릭하여 로컬 PC의 PDF 또는 Word 형식의 기초서류를 선택하고 업로드합니다.
2. **진행 상태 확인:** 업로드된 문서의 검토 진행 상태(업로드 중, 파싱 중, 검토 중, 검토 완료)를 실시간으로 확인합니다.
3. **검토 결과 확인:** "검토 완료" 알림을 받은 후, 해당 문서의 검토 결과 화면으로 이동합니다.
4. **위반 사항 시각화:** 문서 뷰어에서 원본 문서와 유사하게 렌더링된 문서 내 위반 문구가 하이라이팅되어 표시됩니다. 사이드바에는 위반 유형, 검토 의견, 제안 수정 사항이 리스트로 제공됩니다.
5. **위반 사항 상세 확인 및 결정:** 하이라이팅된 문구를 클릭하면 해당 위반 사항의 상세 정보와 함께 "변환 승인" 또는 "변환 거절" 옵션을 선택할 수 있습니다. 예를 들어, "1천만원"이 "10,000,000원"으로 변환될 것인지 승인/거절합니다.
6. **일괄 처리:** 여러 위반 사항에 대해 "모두 변환 승인" 또는 "모두 변환 거절"을 선택할 수 있습니다.
7. **최종 변환 요청:** 모든 위반 사항에 대한 결정을 완료한 후 "최종 변환" 버튼을 클릭합니다.
8. **변환된 문서 확인:** 시스템은 사용자의 결정에 따라 문구를 수정하여 PDF 또는 Word 형식으로 변환하고, 변환된 문서를 다운로드합니다.

## 4. Feature Requirements
### 4.1. Core Features

| Feature | Description | Priority | Dependencies | Acceptance Criteria |
|---|---|---|---|---|
| **문서 업로드 기능** | PDF 및 Word 형식의 대용량 문서(1000페이지 이상)를 웹 인터페이스를 통해 업로드. | P0 | 문서 저장소 | - PDF, Word 파일 업로드 가능 <br> - 1000페이지 이상 파일 업로드 성공 <br> - 업로드 진행률 표시 |
| **표준 가이드 기반 자동 검토 기능** | 업로드된 문서에 대해 등록된 표준 가이드를 자동으로 적용하여 준수 여부 검토 및 위반 사항 식별. | P0 | docling, Pororo, bge-m3, GPT-OSS-120B, 표준 가이드 관리 | - 4가지 유형의 가이드 규칙 적용 <br> - 위반 사항 정확하게 식별 (95% 이상) |
| **검토 결과 시각화 및 리포팅** | 검토 결과를 직관적으로 시각화하고, 위반 사항에 대한 상세 리포트 생성. 오류 발생 지점 및 제안 수정 사항 표시. | P0 | 문서 뷰어, 검토 결과 관리 | - 문서 뷰어 내 위반 문구 하이라이팅 <br> - 사이드바에 검토 의견 및 제안 수정 사항 표시 <br> - 위반 문구별 변환 승인/거절 옵션 |
| **검토 진행 상황 실시간 확인** | 업로드된 문서의 검토 진행 상황(파싱, 검토, 변환 등)을 사용자에게 실시간으로 제공. | P0 | 백엔드 처리 상태, 프론트엔드 업데이트 | - 진행 단계별 상태 메시지 표시 <br> - 새로고침 없이 상태 자동 업데이트 |
| **표준 가이드 관리 기능** | 관리자가 웹 기반 관리자 페이지를 통해 표준 가이드 규칙(정규식, 패턴, 금지 표현 등)을 추가, 수정, 삭제. | P0 | 표준 가이드 관리 서비스, 데이터베이스 | - 규칙 유형별 등록/수정/삭제 가능 <br> - 규칙 버전 관리 기능 |
| **문서 자동 변환 기능** | 검토된 문서를 '규칙 자동 추출 서비스'가 활용하기 용이한 형태로 자동 변환 및 추출. 원본 형식(PDF/Word)으로 변환. | P0 | 검토 결과, 문서 파싱/변환 모듈 | - 사용자 결정에 따라 문서 내용 수정 후 변환 <br> - 원본 형식(PDF/Word)으로 변환 <br> - 변환된 문서의 핵심 정보 및 구조 보존 |
| **사용자별 권한 관리** | 사용자 그룹별로 문서 업로드, 검토 결과 확인, 표준 가이드 관리 등에 대한 접근 및 수정 권한 설정. | P1 | 인증/인가 모듈, 데이터베이스 | - 역할 기반 권한 설정 (예: 개발자, 관리자) <br> - 권한 없는 기능 접근 시도 시 에러 처리 |

### 4.2. Feature Specifications
- **문서 업로드:**
    - 파일 크기 제한: 최대 100MB (초기)
    - 지원 형식: PDF (.pdf), Word (.docx)
    - 업로드 방식: Drag & Drop, 파일 선택 다이얼로그
- **표준 가이드 기반 자동 검토:**
    - **패턴 준수 검토:** 정규식 매칭 및 bge-m3 Embedding 유사도(임계값 0.8 이상) 비교. 최종 판단은 GPT-OSS-120B 활용.
    - **표현 방식 준수 검토:** Pororo NER로 객체 식별 후, 정의된 표준 표현 방식과 일치 여부 검토.
    - **표준코드 준수 검토:** Pororo NER로 질병/수술/행위명 및 코드 식별 후, 내부 매핑 테이블과 bge-m3 Embedding 유사도(임계값 0.9 이상) 비교.
    - **금지 표현 검토:** GPT-OSS-120B로 증강된 금지 표현 목록과 bge-m3 Embedding 유사도(임계값 0.7 이상) 비교. 최종 판단은 GPT-OSS-120B 활용.
- **검토 결과 시각화:**
    - 문서 뷰어는 Markdown 파싱 결과를 기반으로 HTML 렌더링.
    - 위반 문구는 특정 CSS 클래스를 적용하여 하이라이팅.
    - 사이드바에는 위반 유형, 검토 의견, 제안 수정 사항 및 해당 위반 문구의 Markdown 내 라인 번호/위치 정보 제공.
- **문서 자동 변환:**
    - 사용자가 선택한 "변환 승인" 옵션에 따라 Markdown 데이터를 수정.
    - 수정된 Markdown 데이터를 docling을 사용하여 PDF 또는 Word 형식으로 재변환.
    - 변환된 문서의 레이아웃, 폰트, 이미지 등은 원본 문서의 특성을 최대한 유지. (단, 이미지 파싱은 현재 고려하지 않음)

### 4.3. User Interface Requirements
- **와이어프레임/UI 플로우:** Figma 또는 Sketch를 사용하여 주요 페이지(문서 업로드, 검토 결과, 표준 가이드 관리)의 와이어프레임 및 사용자 플로우 정의.
- **디자인 시스템:** 일관된 사용자 경험을 위해 재사용 가능한 UI 컴포넌트 라이브러리(예: Ant Design, Material-UI) 사용.
- **반응형 디자인:** 다양한 화면 크기(데스크톱, 태블릿)에 최적화된 UI 제공.

## 5. API Specifications
### 5.1. API Endpoints

| Method | Endpoint | Description | Request | Response |
|---|---|---|---|---|
| POST | `/api/documents/upload` | 문서 업로드 및 검토 요청 | `multipart/form-data` (file: `document.pdf` or `document.docx`) | `202 Accepted` |
| GET | `/api/documents/{id}/status` | 문서 검토 진행 상태 조회 | - | `200 OK` (status: `UPLOADING`, `PARSING`, `REVIEWING`, `COMPLETED`, `FAILED`) |
| GET | `/api/documents/{id}/review-results` | 문서 검토 결과 조회 | - | `200 OK` (JSON: `[{violationType: "pattern", message: "...", location: {page:1, start:10, end:20}, suggestedFix: "...", decision: "PENDING"}]`) |
| POST | `/api/documents/{id}/review-results/decide` | 검토 결과에 대한 사용자 결정 반영 | `200 OK` (JSON: `[{violationId: "uuid", decision: "APPROVE"|"REJECT"}, ...]`) | `200 OK` |
| POST | `/api/documents/{id}/convert` | 최종 문서 변환 요청 | - | `202 Accepted` |
| GET | `/api/documents/{id}/download` | 변환된 문서 다운로드 | - | `200 OK` (file: `converted.pdf` or `converted.docx`) |
| GET | `/api/documents/{id}/markdown` | 파싱된 Markdown 내용 조회 | - | `200 OK` (text/markdown) |
| GET | `/api/guides` | 표준 가이드 목록 조회 | - | `200 OK` (JSON: `[{id: "uuid", name: "...", type: "...", rules: [...]}]`) |
| POST | `/api/guides` | 새로운 표준 가이드 추가 | `201 Created` (JSON: `{name: "...", type: "...", rules: [...]}`) | `201 Created` |
| PUT | `/api/guides/{id}` | 표준 가이드 수정 | `200 OK` (JSON: `{id: "uuid", name: "...", type: "...", rules: [...]}`) | `200 OK` |
| DELETE | `/api/guides/{id}` | 표준 가이드 삭제 | - | `204 No Content` |
| POST | `/api/users/login` | 사용자 로그인 | `200 OK` (JSON: `{username: "...", password: "..."}`) | `200 OK` (token: `jwt_token`) |
| GET | `/api/users/me` | 현재 사용자 정보 조회 | - | `200 OK` (JSON: `{username: "...", roles: ["ADMIN", "DEVELOPER"]}`) |
| PUT | `/api/users/{id}/roles` | 사용자 권한 변경 (관리자 전용) | `200 OK` (JSON: `{roles: ["ADMIN", "DEVELOPER"]}`) | `200 OK` |

### 5.2. Error Handling
- **HTTP Status Code:** 표준 HTTP 상태 코드를 사용하여 응답. (예: 200 OK, 201 Created, 202 Accepted, 204 No Content, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 500 Internal Server Error, 503 Service Unavailable)
- **Error Response Body:** 에러 발생 시 JSON 형식의 에러 메시지 반환.
  ```json
  {
    "timestamp": "2024-05-15T10:30:00Z",
    "status": 400,
    "error": "Bad Request",
    "message": "Invalid file format. Only PDF and Word documents are allowed.",
    "path": "/api/documents/upload"
  }
  ```
- **외부 API 에러 처리:** 외부 API 호출 실패 시 Circuit Breaker 패턴을 적용하여 시스템 전체 장애 방지. 재시도 로직(Exponential Backoff 포함) 구현. 특정 횟수 이상 실패 시 알림 발생.

## 6. Data Models
### 6.1. Database Schema
- **Document (문서)**
    - `id` (PK, UUID)
    - `user_id` (FK to User.id)
    - `original_filename` (VARCHAR)
    - `storage_path` (VARCHAR) // 원본 문서 저장 경로
    - `markdown_path` (VARCHAR) // Markdown 변환 문서 저장 경로
    - `converted_path` (VARCHAR) // 최종 변환 문서 저장 경로
    - `status` (ENUM: `UPLOADING`, `PARSING`, `REVIEWING`, `COMPLETED`, `FAILED`)
    - `upload_time` (TIMESTAMP)
    - `review_start_time` (TIMESTAMP)
    - `review_end_time` (TIMESTAMP)
    - `conversion_time` (TIMESTAMP)
- **Guide (표준 가이드)**
    - `id` (PK, UUID)
    - `name` (VARCHAR)
    - `description` (TEXT)
    - `type` (ENUM: `PATTERN`, `EXPRESSION`, `CODE_MAPPING`, `FORBIDDEN_PHRASE`)
    - `version` (INT)
    - `created_at` (TIMESTAMP)
    - `updated_at` (TIMESTAMP)
- **GuideRule (가이드 규칙)**
    - `id` (PK, UUID)
    - `guide_id` (FK to Guide.id)
    - `rule_content` (JSONB) // 정규식, 패턴 문장, 금지 표현 목록 등 규칙 상세 내용
    - `priority` (INT)
    - `is_active` (BOOLEAN)
- **ReviewResult (검토 결과)**
    - `id` (PK, UUID)
    - `document_id` (FK to Document.id)
    - `guide_rule_id` (FK to GuideRule.id)
    - `violation_type` (ENUM: `PATTERN`, `EXPRESSION`, `CODE_MAPPING`, `FORBIDDEN_PHRASE`)
    - `violated_text` (TEXT) // 위반된 원본 텍스트
    - `suggested_fix` (TEXT) // 제안 수정 사항
    - `location` (JSONB) // `{page:int, start_offset:int, end_offset:int, line_num:int, char_start:int, char_end:int}`
    - `review_comment` (TEXT)
    - `user_decision` (ENUM: `PENDING`, `APPROVE`, `REJECT`)
    - `created_at` (TIMESTAMP)
    - `updated_at` (TIMESTAMP)
- **CodeMapping (표준코드 매핑)**
    - `id` (PK, UUID)
    - `original_term` (VARCHAR) // 감기
    - `standard_code` (VARCHAR) // J00
    - `standard_name` (VARCHAR) // 급성 비인두염
    - `embedding_vector` (VECTOR) // bge-m3 임베딩 벡터

### 6.2. Data Flow Diagrams (describe in text)
1. **문서 업로드:** 사용자 -> Frontend -> Backend (문서 업로드 API) -> Object Storage (원본 문서 저장) -> Database (문서 메타데이터 저장) -> Message Queue (검토 요청 발행).
2. **문서 파싱:** Message Queue (검토 요청) -> 문서 처리 서비스 (docling 사용, PDF/Word -> Markdown) -> Object Storage (Markdown 문서 저장) -> Database (Markdown 경로 업데이트) -> Message Queue (파싱 완료 알림).
3. **가이드 검토:** Message Queue (파싱 완료 알림) -> 가이드 검토 서비스 -> Markdown 문서 (Object Storage) 읽기 -> Pororo (NER) -> bge-m3 (외부 API, Embedding) -> GPT-OSS-120B (외부 API, LLM) -> Database (ReviewResult 저장) -> Message Queue (검토 완료 알림).
4. **결과 시각화:** 사용자 -> Frontend (검토 결과 API) -> Backend (검토 결과 조회) -> Database (ReviewResult) -> Markdown 문서 (Object Storage) 읽기 -> Frontend (문서 뷰어 렌더링 및 위반 사항 하이라이팅).
5. **문서 변환:** 사용자 -> Frontend (변환 요청 API) -> Backend (문서 변환 서비스) -> Database (사용자 결정) -> Markdown 문서 (Object Storage) 읽기 -> 문서 처리 서비스 (docling 사용, Markdown -> PDF/Word) -> Object Storage (변환 문서 저장) -> Message Queue (변환 완료 알림).
6. **외부 연동:** Message Queue (변환 완료 알림) -> 외부 연동 모듈 -> '규칙 자동 추출 서비스' API 호출 (변환 문서 전송).

### 6.3. Data Validation Rules
- **문서 업로드:** 파일 형식 (PDF, Word), 파일 크기 제한 (100MB), 파일 이름 유효성.
- **표준 가이드 규칙:** 정규식 패턴 유효성 검증, 금지 표현 목록 길이 제한, 필수 필드(이름, 유형 등) 존재 여부.
- **데이터 일관성:** FK 제약 조건, Enum 값 유효성 검증.

## 7. Performance Requirements
### 7.1. Performance Metrics

| Metric | Target | Measurement Method |
|---|---|---|
| **문서 업로드 후 검토 결과 확인 시간 (1000p)** | 30분 이내 | 사용자 업로드 완료 시점부터 검토 결과 화면 로딩 완료 시점까지 |
| **시간당 문서 처리량 (1000p)** | 5건 이상 | 시스템이 1시간 동안 성공적으로 처리하는 1000페이지 문서 수 |
| **문서 파싱 및 Markdown 변환 속도 (1000p)** | 5분 이내 | PDF/Word 파일을 Markdown으로 변환 완료까지의 시간 |
| **규칙 적용 및 위반 식별 속도 (1000p)** | 10분 이내 | Markdown 데이터에 표준 가이드 규칙 적용 및 위반 사항 식별 완료까지의 시간 |
| **API 응답 시간 (주요)** | 200ms 이내 | `/api/documents/{id}/status`, `/api/documents/{id}/review-results` |
| **동시 사용자 수** | 10명 (초기), 50명 (확장) | 동시 접속하여 문서 업로드 및 검토 결과 확인 시 시스템 안정성 유지 |

### 7.2. Scalability Requirements
- **문서 처리량:** 월별 수백 건의 대용량 문서 처리를 위해 백엔드 서비스의 수평적 확장이 용이해야 합니다. (컨테이너 오케스트레이션 활용)
- **동시 사용자 수:** 초기 10명에서 향후 50명 이상으로 증가할 경우를 대비하여 로드밸런서 및 오토스케일링 그룹을 통한 자원 확장이 가능해야 합니다.
- **데이터 증가:** 처리된 문서 및 메타데이터의 지속적인 증가에 대비하여 Object Storage 및 데이터베이스의 스토리지를 유연하게 확장할 수 있어야 합니다. (클라우드 서비스 활용 또는 분산 스토리지 시스템)
- **피크 로드 처리:** 표준 가이드 변경 등으로 인한 대량 문서 재검토 요청 시 발생하는 피크 로드를 처리할 수 있도록, 메시지 큐 기반의 비동기 처리와 분산 처리 아키텍처를 도입하여 시스템 부하를 분산합니다.

### 7.3. Optimization Strategies
- **비동기 처리:** 문서 업로드, 파싱, 검토, 변환 등 시간이 오래 걸리는 작업은 비동기적으로 처리하여 사용자 경험 저해 방지. (메시지 큐 활용)
- **캐싱:** 외부 API 호출 결과 및 자주 조회되는 표준 가이드 규칙은 Redis 등의 캐시 시스템을 활용하여 응답 시간 단축 및 외부 API 부하 감소.
- **병렬 처리:** 대용량 문서 처리 시 문서 내 페이지 단위 또는 섹션 단위로 병렬 처리하여 전체 처리 시간 단축.
- **데이터베이스 최적화:** 인덱싱, 쿼리 최적화, 연결 풀링 등을 통해 데이터베이스 성능 향상.
- **외부 API 호출 관리:** Circuit Breaker, 재시도, 레이트 리미팅(Rate Limiting) 등을 통해 외부 API의 안정성 및 효율적 사용 보장.

## 8. Testing & Quality Assurance
### 8.1. Testing Strategy
- **단위 테스트 (Unit Test):** 각 모듈 및 컴포넌트의 개별 기능 검증. (예: 문서 파싱 로직, 가이드 규칙 매칭 로직)
- **통합 테스트 (Integration Test):** 여러 모듈 간의 연동 및 데이터 흐름 검증. (예: 문서 업로드 후 파싱, 검토, 변환까지의 전체 흐름)
- **종단간 테스트 (End-to-End Test):** 실제 사용자 시나리오를 기반으로 시스템 전체 기능 검증. (예: 사용자 문서 업로드부터 변환된 문서 다운로드까지)
- **성능 테스트 (Performance Test):** 부하 테스트, 스트레스 테스트를 통해 시스템의 성능 요구사항 충족 여부 확인.
- **회귀 테스트 (Regression Test):** 코드 변경 후 기존 기능의 정상 동작 여부 확인.

### 8.2. Acceptance Criteria
- 모든 P0 기능은 100% 동작해야 합니다.
- P1 기능은 90% 이상 동작해야 합니다.
- 주요 성능 지표(응답 시간, 처리량)는 정의된 목표를 달성해야 합니다.
- 보안 취약점은 심각도에 따라 적절히 해결되어야 합니다.
- 사용자 인터페이스는 사용성 요구사항을 충족해야 합니다.

### 8.3. Quality Metrics
- **코드 커버리지:** 단위 테스트 코드 커버리지 80% 이상.
- **결함 밀도:** 릴리스 전 심각도 높은 결함 0건.
- **성능 벤치마크:** 부하 테스트 결과, 정의된 TPS(Transaction Per Second) 및 응답 시간 목표 달성.
- **외부 API 성공률:** 외부 API 호출 성공률 99.9% 이상.

## 9. Deployment & DevOps
### 9.1. Deployment Strategy
- **CI/CD 파이프라인:** Jenkins, GitLab CI/CD 또는 GitHub Actions를 활용하여 자동화된 빌드, 테스트, 배포 파이프라인 구축.
- **환경:** 개발(Dev), 스테이징(Staging), 운영(Production) 환경 분리.
- **컨테이너 기반 배포:** 모든 서비스는 Docker 컨테이너로 패키징하고 Kubernetes 클러스터에 배포 (향후 확장 고려).
- **무중단 배포:** 롤링 업데이트(Rolling Update) 전략을 통해 서비스 중단 없이 배포.

### 9.2. Monitoring & Logging
- **모니터링:** Prometheus를 통해 시스템 자원(CPU, Memory, Disk), 서비스 지표(API Latency, Error Rate, Throughput)를 수집하고 Grafana 대시보드를 통해 시각화.
- **알림:** 정의된 임계치 초과 시 Slack, Email 등으로 알림 발송.
- **로깅:** ELK Stack (Elasticsearch, Logstash, Kibana)을 활용하여 모든 서비스의 로그를 중앙 집중화하고 검색 및 분석 용이성 확보.
- **트레이싱:** OpenTelemetry 또는 Zipkin을 활용하여 분산 트랜잭션 추적.

### 9.3. Rollback Procedures
- **버전 관리:** 모든 배포 가능한 아티팩트(컨테이너 이미지, 설정 파일)는 버전 관리 시스템에 저장.
- **자동 롤백:** 배포 실패 또는 서비스 이상 감지 시 이전 안정적인 버전으로 자동 롤백 기능 구현.
- **수동 롤백:** 필요 시 관리자가 특정 버전으로 수동 롤백 가능.

## 10. Timeline & Milestones

| Phase | Deliverables | Timeline | Dependencies |
|---|---|---|---|
| **Phase 1: 설계 및 초기 개발** | - 아키텍처 설계 완료 <br> - 핵심 백엔드 API 개발 (문서 업로드, 파싱, Markdown 변환) <br> - Pororo NER 통합 <br> - 초기 DB 스키마 및 저장소 구성 | 2개월 | - BRD 승인 <br> - 개발팀 리소스 확보 |
| **Phase 2: 가이드 검토 엔진 개발** | - 표준 가이드 관리 기능 개발 <br> - 4가지 유형의 가이드 검토 로직 구현 (정규식, Embedding, LLM 연동) <br> - bge-m3, GPT-OSS-120B 외부 API 연동 <br> - 검토 결과 저장 및 조회 API 개발 | 3개월 | - Phase 1 완료 <br> - 외부 API 접근 권한 확보 |
| **Phase 3: 프론트엔드 및 시각화** | - 사용자 인터페이스 개발 (문서 업로드, 검토 결과 뷰어) <br> - 검토 결과 시각화 및 리포팅 기능 구현 <br> - 사용자 결정 (변환 승인/거절) 기능 개발 <br> - 사용자 권한 관리 UI 개발 | 2개월 | - Phase 2 완료 <br> - UI/UX 디자인 확정 |
| **Phase 4: 최종 변환 및 연동** | - 문서 자동 변환 기능 구현 (Markdown -> PDF/Word) <br> - '규칙 자동 추출 서비스' 연동 모듈 개발 <br> - 엔드투엔드 테스트 및 성능 튜닝 <br> - 보안 강화 및 배포 자동화 | 2개월 | - Phase 3 완료 <br> - '규칙 자동 추출 서비스' API 사양 확정 |
| **Phase 5: 안정화 및 출시** | - 시스템 통합 테스트 <br> - 사용자 교육 및 문서화 <br> - 베타 테스트 및 피드백 반영 <br> - 최종 출시 | 1개월 | - Phase 4 완료 |

## 11. Assumptions & Constraints
### 11.1. Technical Assumptions
- **docling 라이브러리:** docling 라이브러리가 PDF/Word 문서의 텍스트 파싱 및 Markdown 변환을 안정적으로 수행하며, 향후에도 유지보수가 활발할 것으로 가정합니다. 이미지 파싱은 현재 범위에서 제외됩니다.
- **외부 AI API 안정성:** bge-m3 및 GPT-OSS-120B (Langchain 경유) 외부 API는 충분한 가용성과 성능을 제공하며, API 정책 변경이나 서비스 중단과 같은 문제가 발생하지 않을 것으로 가정합니다.
- **Pororo 성능:** Pororo 라이브러리가 내부 라이브러리로서 적절한 성능과 정확도를 제공할 것으로 가정합니다.
- **표준 가이드 형식:** 표준 가이드 규칙은 시스템이 파싱하고 적용할 수 있는 형태로 제공될 것으로 가정합니다. (정규식, 특정 패턴, 금지 표현 목록 등)
- **레거시 시스템 연동:** '규칙 자동 추출 서비스'의 API 사양 및 데이터 교환 방식이 명확히 정의되어 제공될 것으로 가정합니다.

### 11.2. Resource Constraints
- **인력:** 프로젝트를 위한 개발 인력은 제한적이며, 핵심 기능 개발에 집중해야 합니다.
- **예산:** 외부 유료 API 사용 및 클라우드 인프라 운영에 대한 예산 제약이 있을 수 있습니다.
- **시간:** BRD에 명시된 출시 목표 날짜(2026-02-02)를 준수해야 합니다.

### 11.3. External Dependencies
- **규칙 자동 추출 서비스:** 이 서비스의 API 사양 및 안정성에 전적으로 의존합니다.
- **표준 가이드 제공 주체:** 보험 기초서류의 표준 가이드 정의 및 업데이트를 담당하는 부서 또는 기관의 협조에 의존합니다.
- **외부 클라우드 서비스 제공자:** bge-m3 및 GPT-OSS-120B API를 제공하는 클라우드 서비스 제공자의 정책 및 안정성에 의존합니다.
- **내부 보안 및 인프라 팀:** 시스템 배포 및 운영을 위한 보안 정책 준수 및 인프라 지원에 의존합니다.