# DocumentGuideReivew - Implementation Plan

## Prototype Overview
DocumentGuideReivew는 보험 기초서류(약관, 별지 등) 작성 시 표준 가이드 준수 여부를 자동으로 확인하고, 규칙 추출이 용이하도록 문서를 변환하는 웹 서비스입니다. 사용자는 PDF 또는 Word 문서를 업로드하고, 시스템은 이를 Markdown으로 파싱한 후 NER, 임베딩, LLM 기술을 활용하여 표준 가이드 준수 여부를 검토합니다. 검토 결과는 시각적으로 제공되며, 사용자는 위반 사항을 확인하고 수정 여부를 결정할 수 있습니다. 최종적으로 사용자의 결정에 따라 문서를 다시 PDF 또는 Word로 변환하여 '규칙 자동 추출 서비스'와 연동 가능한 형태로 제공합니다. 이 시스템은 보험 상품 개발부터 계약 및 보상 시스템 연동까지의 업무 효율성을 극대화하는 것을 목표로 합니다.

---

# Implementation Prompt List

## Phase 0: Project Setup & Configuration
### 0.1 Initial Project Setup
- [ ] **Initialize Backend Project (FastAPI):** — Create the core backend application using FastAPI (Python) as chosen in the tech stack. Set up basic project structure, build tools (Poetry/pipenv for Python), and a `README.md` with setup instructions.
  - **Acceptance Criteria:** Project successfully initialized, basic "Hello World" endpoint accessible, and build process configured.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** None
  - **Tags:** Backend, Setup, Core
- [ ] **Initialize Frontend Project (React.js/Vue.js):** — Create the core frontend application using React.js or Vue.js. Set up basic project structure, package manager (npm/yarn), and a `README.md` with setup instructions.
  - **Acceptance Criteria:** Project successfully initialized, basic "Hello World" page accessible, and development server configured.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** None
  - **Tags:** Frontend, Setup, Core
- [ ] **Setup Version Control (Git):** — Initialize a Git repository for both frontend and backend, configure `.gitignore` files, and establish initial commit structure.
  - **Acceptance Criteria:** Git repository created, essential files ignored, and initial commits pushed.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** None
  - **Tags:** DevOps, Setup
- [ ] **Configure Docker for Backend & Frontend:** — Create `Dockerfile`s for both backend and frontend applications to enable containerization.
  - **Acceptance Criteria:** Both applications can be built into Docker images and run as containers.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Initial project setup
  - **Tags:** DevOps, Containerization
- [ ] **Set up Database (PostgreSQL) & ORM:** — Provision a PostgreSQL database instance (local for development) and configure the chosen ORM (e.g., JPA for Spring Boot, SQLAlchemy for FastAPI) to connect to it. Define initial migrations.
  - **Acceptance Criteria:** Backend can connect to PostgreSQL, and basic `User` model can be created and migrated.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Backend project setup
  - **Tags:** Backend, Database, Setup
- [ ] **Set up Object Storage (MinIO/AWS S3):** — Configure an object storage solution (MinIO for local development, AWS S3 for cloud) and integrate it with the backend for file storage operations.
  - **Acceptance Criteria:** Backend service can successfully upload, download, and delete files from the object storage.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Backend project setup
  - **Tags:** Backend, Infrastructure, Storage
- [ ] **Set up Message Queue (Kafka/RabbitMQ):** — Install and configure a message queue system (e.g., RabbitMQ for simplicity or Kafka for scalability) and integrate it with the backend for asynchronous processing.
  - **Acceptance Criteria:** Backend service can publish messages to and consume messages from the queue.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Backend project setup
  - **Tags:** Backend, Infrastructure, Asynchronous
- [ ] **Integrate Redis for Caching:** — Set up a Redis instance and integrate it into the backend for caching external API call results and frequently accessed data.
  - **Acceptance Criteria:** Backend service can store and retrieve data from Redis, with basic caching logic implemented for a sample endpoint.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Backend project setup
  - **Tags:** Backend, Caching, Performance

## Phase 1: Core UI Components (Atoms)
### 1.1 Design System & Basic Components
- [ ] **Implement Design System Basics:** — Set up a UI component library (e.g., Ant Design, Material-UI) or establish a custom design system foundation for consistent UI/UX.
  - **Acceptance Criteria:** Chosen UI library integrated, or basic styling conventions (colors, typography) defined.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Frontend project setup
  - **Tags:** Frontend, UI, Design System
- [ ] **Build `Button` Component:** — Create a reusable `Button` component supporting primary, secondary, and ghost variants, different sizes (sm, md, lg), and a loading state.
  - **Acceptance Criteria:** Component renders correctly with all specified variants and states.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, UI, Component
- [ ] **Build `Input` Component:** — Create a reusable `Input` component for text input, supporting various types (text, password), error states, and labels.
  - **Acceptance Criteria:** Component renders correctly with different types and error messages.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, UI, Component
- [ ] **Build `LoadingSpinner` Component:** — Create a simple, animated loading spinner component to indicate ongoing processes.
  - **Acceptance Criteria:** Spinner animates correctly and can be easily integrated into other components.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, UI, Component

## Phase 2: Composite Components (Molecules)
### 2.1 Form and Layout Elements
- [ ] **Build `FileUpload` Component:** — Create a component for uploading PDF/Word files, supporting drag-and-drop and file selection dialogs. Include visual feedback for upload progress.
  - **Acceptance Criteria:** Files can be selected and dropped, progress bar updates, and file type/size validation messages are displayed.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Button`, `LoadingSpinner`
  - **Tags:** Frontend, UI, Component, FileUpload
- [ ] **Build `ProgressBar` Component:** — Create a component to display the progress of document processing stages (uploading, parsing, reviewing, converting).
  - **Acceptance Criteria:** Progress bar accurately reflects numerical progress and can display different stages.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, UI, Component
- [ ] **Build `Alert/Toast` Notification Component:** — Implement a system for displaying ephemeral messages to the user (e.g., success, error, info notifications).
  - **Acceptance Criteria:** Notifications appear, display content, and disappear after a set time or user interaction.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, UI, Component, Notification

## Phase 3: Feature Components (Organisms)
### 3.1 Document Review UI
- [ ] **Build `DocumentViewer` Component:** — Develop a component to render Markdown content as HTML, displaying the document in a format similar to the original.
  - **Acceptance Criteria:** Markdown text is correctly rendered, and basic formatting (headings, paragraphs) is preserved.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, UI, Document
- [ ] **Build `ReviewSidebar` Component:** — Create a sidebar component to display a list of detected violations, including type, message, suggested fix, and location.
  - **Acceptance Criteria:** Sidebar displays violation details clearly and can highlight corresponding sections in the `DocumentViewer`.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `DocumentViewer`
  - **Tags:** Frontend, UI, Document, Review
- [ ] **Build `ViolationDecision` Component:** — Implement a component within the `ReviewSidebar` or `DocumentViewer` to allow users to approve or reject suggested fixes for each violation.
  - **Acceptance Criteria:** Users can select "Approve" or "Reject" for each violation, and their decision is recorded.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `ReviewSidebar`, `Button`
  - **Tags:** Frontend, UI, Document, Review

## Phase 4: Database Schema & Models
### 4.1 Data Model Definition
- [ ] **Define `User` Model:** — Create the `User` model in the database schema, including fields for `id`, `username`, `password_hash`, `email`, `roles` (array/enum), `created_at`, `updated_at`.
  - **Acceptance Criteria:** `User` table created in DB, and ORM entities/models are defined.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Database setup
  - **Tags:** Backend, Database, Model
- [ ] **Define `Document` Model:** — Create the `Document` model as specified in the PRD, including `id`, `user_id`, `original_filename`, `storage_path`, `markdown_path`, `converted_path`, `status` (ENUM), `upload_time`, `review_start_time`, `review_end_time`, `conversion_time`.
  - **Acceptance Criteria:** `Document` table created in DB, and ORM entities/models are defined.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Database setup, `User` model
  - **Tags:** Backend, Database, Model
- [ ] **Define `Guide` Model:** — Create the `Guide` model, including `id`, `name`, `description`, `type` (ENUM), `version`, `created_at`, `updated_at`.
  - **Acceptance Criteria:** `Guide` table created in DB, and ORM entities/models are defined.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Database setup
  - **Tags:** Backend, Database, Model
- [ ] **Define `GuideRule` Model:** — Create the `GuideRule` model, including `id`, `guide_id` (FK), `rule_content` (JSONB), `priority`, `is_active`.
  - **Acceptance Criteria:** `GuideRule` table created in DB, and ORM entities/models are defined, with correct foreign key relationship to `Guide`.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Database setup, `Guide` model
  - **Tags:** Backend, Database, Model
- [ ] **Define `ReviewResult` Model:** — Create the `ReviewResult` model, including `id`, `document_id` (FK), `guide_rule_id` (FK), `violation_type` (ENUM), `violated_text`, `suggested_fix`, `location` (JSONB), `review_comment`, `user_decision` (ENUM), `created_at`, `updated_at`.
  - **Acceptance Criteria:** `ReviewResult` table created in DB, and ORM entities/models are defined, with correct foreign key relationships.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Database setup, `Document` model, `GuideRule` model
  - **Tags:** Backend, Database, Model
- [ ] **Define `CodeMapping` Model:** — Create the `CodeMapping` model, including `id`, `original_term`, `standard_code`, `standard_name`, `embedding_vector` (VECTOR type, potentially requiring a VectorDB integration if not directly supported by PostgreSQL).
  - **Acceptance Criteria:** `CodeMapping` table created in DB, ORM entities/models defined, and vector storage mechanism confirmed.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Database setup, VectorDB (if needed)
  - **Tags:** Backend, Database, Model, AI/ML
- [ ] **Integrate VectorDB (OpenSearch) for `CodeMapping` embeddings:** — If PostgreSQL's vector capabilities are insufficient or OpenSearch is preferred, integrate OpenSearch as a VectorDB for `CodeMapping` embeddings.
  - **Acceptance Criteria:** Backend service can store and query vector embeddings in OpenSearch.
  - **Priority:** P1
  - **Effort:** High
  - **Dependencies:** `CodeMapping` model, Backend project setup
  - **Tags:** Backend, Database, AI/ML, Infrastructure

## Phase 5: API Layer
### 5.1 Document Management APIs
- [ ] **Implement Document Upload API (`POST /api/documents/upload`):** — Create an API endpoint to handle PDF/Word file uploads. Store the original file in object storage and create a `Document` entry in the database with `UPLOADING` status. Publish a message to the message queue to trigger parsing.
  - **Acceptance Criteria:** API successfully receives files, saves them, creates DB entry, and publishes message. Returns `202 Accepted`.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Document` model, Object Storage, Message Queue
  - **Tags:** Backend, API, Document
- [ ] **Implement Document Status API (`GET /api/documents/{id}/status`):** — Create an API endpoint to retrieve the current processing status of a document.
  - **Acceptance Criteria:** API returns the correct status (UPLOADING, PARSING, REVIEWING, COMPLETED, FAILED) for a given document ID.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** `Document` model
  - **Tags:** Backend, API, Document
- [ ] **Implement Document Review Results API (`GET /api/documents/{id}/review-results`):** — Create an API endpoint to fetch all review results (violations) for a specific document.
  - **Acceptance Criteria:** API returns a list of `ReviewResult` objects for the document, including violation details, location, and suggested fixes.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `ReviewResult` model
  - **Tags:** Backend, API, Document, Review
- [ ] **Implement Document Review Decision API (`POST /api/documents/{id}/review-results/decide`):** — Create an API endpoint to record user decisions (approve/reject) for specific review results.
  - **Acceptance Criteria:** API updates the `user_decision` field for the specified `ReviewResult` entries.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `ReviewResult` model
  - **Tags:** Backend, API, Document, Review
- [ ] **Implement Document Conversion Request API (`POST /api/documents/{id}/convert`):** — Create an API endpoint to trigger the final document conversion process based on user decisions. Publish a message to the message queue.
  - **Acceptance Criteria:** API receives the conversion request, updates document status, and publishes a message to the queue. Returns `202 Accepted`.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Document` model, Message Queue
  - **Tags:** Backend, API, Document
- [ ] **Implement Converted Document Download API (`GET /api/documents/{id}/download`):** — Create an API endpoint to allow users to download the final converted PDF/Word document from object storage.
  - **Acceptance Criteria:** API retrieves the converted file from object storage and serves it as a download.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Document` model, Object Storage
  - **Tags:** Backend, API, Document
- [ ] **Implement Markdown Content API (`GET /api/documents/{id}/markdown`):** — Create an API endpoint to retrieve the raw Markdown content of a parsed document. This is useful for the `DocumentViewer`.
  - **Acceptance Criteria:** API fetches the Markdown file from object storage and returns its content as plain text.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Document` model, Object Storage
  - **Tags:** Backend, API, Document

### 5.2 Guide Management APIs
- [ ] **Implement Guide List API (`GET /api/guides`):** — Create an API endpoint to retrieve a list of all standard guides.
  - **Acceptance Criteria:** API returns a list of `Guide` objects.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** `Guide` model
  - **Tags:** Backend, API, Guide
- [ ] **Implement Create Guide API (`POST /api/guides`):** — Create an API endpoint to add a new standard guide.
  - **Acceptance Criteria:** API successfully creates a new `Guide` entry in the database. Returns `201 Created`.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Guide` model
  - **Tags:** Backend, API, Guide
- [ ] **Implement Update Guide API (`PUT /api/guides/{id}`):** — Create an API endpoint to modify an existing standard guide.
  - **Acceptance Criteria:** API successfully updates the `Guide` entry in the database.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Guide` model
  - **Tags:** Backend, API, Guide
- [ ] **Implement Delete Guide API (`DELETE /api/guides/{id}`):** — Create an API endpoint to remove a standard guide.
  - **Acceptance Criteria:** API successfully deletes the `Guide` entry and associated `GuideRule` entries. Returns `204 No Content`.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Guide` model, `GuideRule` model
  - **Tags:** Backend, API, Guide

### 5.3 User & Authentication APIs
- [ ] **Implement User Login API (`POST /api/users/login`):** — Create an API endpoint for user authentication, returning a JWT token upon successful login.
  - **Acceptance Criteria:** API validates credentials, generates a JWT, and returns it.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `User` model, Authentication/Authorization module
  - **Tags:** Backend, API, Auth
- [ ] **Implement Current User Info API (`GET /api/users/me`):** — Create a protected API endpoint to retrieve information about the currently authenticated user.
  - **Acceptance Criteria:** API returns user details (e.g., username, roles) for the authenticated user.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Authentication/Authorization module
  - **Tags:** Backend, API, Auth
- [ ] **Implement User Role Update API (`PUT /api/users/{id}/roles`):** — Create a protected API endpoint (admin-only) to update user roles.
  - **Acceptance Criteria:** API successfully updates the roles for a specified user, only when accessed by an administrator.
  - **Priority:** P1
  - **Effort:** Medium
  - **Dependencies:** `User` model, Authentication/Authorization module
  - **Tags:** Backend, API, Auth, Admin

## Phase 6: Business Logic & Utilities
### 6.1 Document Processing Core Logic
- [ ] **Implement Document Parsing & Markdown Conversion Service:** — Develop a backend service that consumes messages from the queue, retrieves the original document from object storage, uses `docling` to parse it, converts it to Markdown, and saves the Markdown to object storage. Updates `Document` status to `PARSING`.
  - **Acceptance Criteria:** Service successfully converts PDF/Word to Markdown, handles large files, and updates document status.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** `docling` library, Object Storage, Message Queue, `Document` model
  - **Tags:** Backend, Logic, Document, AI/ML
- [ ] **Implement Standard Guide Review Engine:** — Develop a backend service that consumes parsed Markdown documents. This service will orchestrate the following sub-modules:
  - **Acceptance Criteria:** Service successfully processes Markdown, calls all sub-modules, and saves `ReviewResult` entries. Updates `Document` status to `REVIEWING` then `COMPLETED` or `FAILED`.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Message Queue, `Document` model, `Guide` model, `GuideRule` model, `ReviewResult` model
  - **Tags:** Backend, Logic, Review, AI/ML
- [ ] **Implement NER Module (Pororo Integration):** — Integrate Pororo library to perform Named Entity Recognition on document text.
  - **Acceptance Criteria:** Module correctly identifies and extracts entities (e.g., disease names, amounts) from text.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Pororo library, Standard Guide Review Engine
  - **Tags:** Backend, Logic, AI/ML
- [ ] **Implement Embedding Similarity Module (bge-m3 Integration):** — Integrate bge-m3 (via external API) to generate embeddings for text snippets and perform similarity comparisons.
  - **Acceptance Criteria:** Module successfully calls bge-m3 API, generates embeddings, and calculates similarity scores above specified thresholds.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** bge-m3 External API, Standard Guide Review Engine, Caching (Redis)
  - **Tags:** Backend, Logic, AI/ML, External API
- [ ] **Implement LLM Integration (GPT-OSS-120B via Langchain):** — Integrate GPT-OSS-120B (via external API and Langchain) for complex pattern judgment and forbidden expression augmentation.
  - **Acceptance Criteria:** Module successfully calls GPT-OSS-120B API, interprets responses for judgment, and augments forbidden expression lists.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** GPT-OSS-120B External API, Langchain, Standard Guide Review Engine, Caching (Redis)
  - **Tags:** Backend, Logic, AI/ML, External API
- [ ] **Implement Pattern Compliance Review Module:** — Develop logic to check document text against `GuideRule`s using regular expressions and embedding similarity with LLM for final judgment.
  - **Acceptance Criteria:** Module correctly identifies pattern violations based on configured rules.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Standard Guide Review Engine, NER Module, Embedding Similarity Module, LLM Integration
  - **Tags:** Backend, Logic, Review
- [ ] **Implement Expression Compliance Review Module:** — Develop logic to check standard expression usage for NER-identified objects.
  - **Acceptance Criteria:** Module correctly identifies non-standard expressions for identified entities.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Standard Guide Review Engine, NER Module
  - **Tags:** Backend, Logic, Review
- [ ] **Implement Standard Code Compliance Review Module:** — Develop logic to check identified disease/surgery/action names against `CodeMapping`s using embedding similarity.
  - **Acceptance Criteria:** Module correctly identifies non-compliant codes or names based on `CodeMapping` data.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Standard Guide Review Engine, NER Module, `CodeMapping` model, Embedding Similarity Module
  - **Tags:** Backend, Logic, Review
- [ ] **Implement Forbidden Expression Review Module:** — Develop logic to identify forbidden expressions using LLM-augmented lists and embedding similarity.
  - **Acceptance Criteria:** Module correctly flags forbidden expressions based on the augmented list.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Standard Guide Review Engine, LLM Integration, Embedding Similarity Module
  - **Tags:** Backend, Logic, Review
- [ ] **Implement Document Re-conversion Service:** — Develop a backend service that consumes conversion request messages from the queue. It will read the Markdown, apply user decisions (approved fixes), and use `docling` to convert the modified Markdown back to PDF/Word. Stores the converted file in object storage and updates `Document` status.
  - **Acceptance Criteria:** Service successfully applies user decisions, converts Markdown to PDF/Word, and saves the final document.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** `docling` library, Object Storage, Message Queue, `Document` model, `ReviewResult` model
  - **Tags:** Backend, Logic, Document

### 6.2 Guide Management Logic
- [ ] **Implement Standard Guide Management Service:** — Develop a service to manage CRUD operations for `Guide` and `GuideRule` entities, including versioning logic for guides.
  - **Acceptance Criteria:** Service can create, read, update, delete guides and their rules, and handles guide versioning.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Guide` model, `GuideRule` model
  - **Tags:** Backend, Logic, Guide

### 6.3 External Integration Logic
- [ ] **Implement "Rule Extraction Service" Integration Module:** — Develop a module to interact with the external "Rule Extraction Service" API. This module will send the final converted document and relevant metadata.
  - **Acceptance Criteria:** Module successfully calls the external API with the correct data format and handles API responses/errors.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Message Queue (for triggering), Converted Document Download API (for data)
  - **Tags:** Backend, Logic, Integration, External API

### 6.4 Authentication & Authorization Logic
- [ ] **Implement JWT-based Authentication:** — Develop the logic for generating, validating, and refreshing JWT tokens for user authentication.
  - **Acceptance Criteria:** Users can log in and receive a valid JWT; protected endpoints require a valid JWT.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `User` model, User Login API
  - **Tags:** Backend, Logic, Auth
- [ ] **Implement Role-Based Access Control (RBAC):** — Develop logic to enforce access control based on user roles (e.g., ADMIN, DEVELOPER) for specific API endpoints and functionalities.
  - **Acceptance Criteria:** Admin-only endpoints are inaccessible to non-admin users; user role updates are restricted.
  - **Priority:** P1
  - **Effort:** Medium
  - **Dependencies:** `User` model, Current User Info API, User Role Update API
  - **Tags:** Backend, Logic, Auth

## Phase 7: Pages & Routing
### 7.1 Core Application Pages
- [ ] **Create Login Page:** — Build the user login page with input fields for username/email and password, and a login button. Handle authentication via the backend API.
  - **Acceptance Criteria:** Users can enter credentials, submit the form, and upon successful login, be redirected to the dashboard.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `Input`, `Button`, User Login API
  - **Tags:** Frontend, Page, Auth
- [ ] **Create Dashboard Page:** — Build the main user dashboard page, displaying a list of uploaded documents, their statuses, and quick actions.
  - **Acceptance Criteria:** Page displays a table/list of documents with their current status and allows navigation to document review.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Document Status API, `ProgressBar`
  - **Tags:** Frontend, Page, Document
- [ ] **Create Document Upload Page:** — Build a dedicated page for uploading new PDF/Word documents.
  - **Acceptance Criteria:** Page includes the `FileUpload` component and initiates the upload process via API.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `FileUpload`, Document Upload API
  - **Tags:** Frontend, Page, Document
- [ ] **Create Document Review Page:** — Build the page where users can view document review results, interact with the `DocumentViewer` and `ReviewSidebar`, and make decisions on violations.
  - **Acceptance Criteria:** Page loads document content and review results, displays them visually, and allows user interaction for decisions.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** `DocumentViewer`, `ReviewSidebar`, Document Review Results API, Document Review Decision API, Markdown Content API
  - **Tags:** Frontend, Page, Document, Review
- [ ] **Create Standard Guide Management Page (Admin):** — Build the administrator page for managing standard guides and their rules.
  - **Acceptance Criteria:** Page allows viewing, adding, editing, and deleting standard guides and their associated rules.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Guide List API, Create Guide API, Update Guide API, Delete Guide API
  - **Tags:** Frontend, Page, Admin, Guide
- [ ] **Implement Frontend Routing:** — Configure client-side routing to navigate between login, dashboard, document upload, document review, and guide management pages. Implement protected routes requiring authentication.
  - **Acceptance Criteria:** Navigation works correctly, and unauthenticated users are redirected to the login page for protected routes.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** All pages, Authentication logic
  - **Tags:** Frontend, Routing

## Phase 8: Client-Side Logic & Hooks
### 8.1 Data Fetching & State Management
- [ ] **Implement Document Status Polling:** — Develop client-side logic to periodically poll the `/api/documents/{id}/status` endpoint to update the document's processing status in real-time on the dashboard and review pages.
  - **Acceptance Criteria:** Document status updates automatically without page refresh.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Document Status API, Dashboard Page, Document Review Page
  - **Tags:** Frontend, Logic, Realtime
- [ ] **Implement Document Review Data Fetching Hook:** — Create a custom React/Vue hook to fetch document Markdown content and review results for the `DocumentReviewPage`.
  - **Acceptance Criteria:** Hook efficiently fetches and manages loading/error states for document and review data.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Document Review Results API, Markdown Content API, Document Review Page
  - **Tags:** Frontend, Logic, Data
- [ ] **Implement User Decision Submission Logic:** — Develop client-side logic to collect user decisions from the `ViolationDecision` components and submit them to the `/api/documents/{id}/review-results/decide` endpoint.
  - **Acceptance Criteria:** User decisions are successfully sent to the backend and UI reflects the updated state.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Document Review Decision API, `ViolationDecision`
  - **Tags:** Frontend, Logic, Interaction
- [ ] **Implement Document Final Conversion Trigger:** — Develop client-side logic to call the `/api/documents/{id}/convert` endpoint after all user decisions are made, and then trigger the download of the final document.
  - **Acceptance Criteria:** Conversion process is initiated, and the final document can be downloaded by the user.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Document Conversion Request API, Converted Document Download API
  - **Tags:** Frontend, Logic, Interaction

## Phase 9: Styling & Theming
### 9.1 Visual Polish
- [ ] **Apply Global Styles & Theming:** — Implement global CSS styles, typography, and color palette based on the design system.
  - **Acceptance Criteria:** All pages and components adhere to the defined visual style.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Design System Basics
  - **Tags:** Frontend, Styling, UI
- [ ] **Implement Responsive Design:** — Ensure all UI components and pages are responsive and adapt well to different screen sizes (desktop, tablet).
  - **Acceptance Criteria:** Layouts and components adjust correctly on various screen resolutions.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** All UI components and pages
  - **Tags:** Frontend, Styling, Responsiveness
- [ ] **Highlight Violations in `DocumentViewer`:** — Implement CSS to visually highlight violated text segments within the `DocumentViewer` based on location data from review results.
  - **Acceptance Criteria:** Specific text spans are highlighted in the document viewer, and clicking them can trigger sidebar updates.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** `DocumentViewer`, Document Review Results API
  - **Tags:** Frontend, Styling, UI

## Phase 10: Testing
### 10.1 Automated Testing
- [ ] **Implement Backend Unit Tests:** — Write comprehensive unit tests for core business logic, services, and utility functions in the backend. Aim for 80% code coverage.
  - **Acceptance Criteria:** All critical backend logic has corresponding unit tests, and tests pass consistently.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Backend Logic
  - **Tags:** Testing, Backend
- [ ] **Implement Backend Integration Tests:** — Write integration tests to verify the interaction between backend services, database, and message queue.
  - **Acceptance Criteria:** Key API endpoints are tested for correct data flow and integration with underlying services.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Backend APIs, Database, Message Queue
  - **Tags:** Testing, Backend
- [ ] **Implement Frontend Component Tests:** — Write unit/component tests for reusable UI components (e.g., `Button`, `Input`, `FileUpload`).
  - **Acceptance Criteria:** All major UI components have tests covering their props, states, and basic interactions.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Frontend Components
  - **Tags:** Testing, Frontend
- [ ] **Implement End-to-End (E2E) Tests:** — Write E2E tests covering critical user journeys, such as document upload, review, decision-making, and final conversion/download.
  - **Acceptance Criteria:** Key user flows are automated and pass consistently.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** All Frontend and Backend features
  - **Tags:** Testing, E2E

### 10.2 Performance & Security Testing
- [ ] **Conduct Performance Testing:** — Perform load and stress tests on the document processing pipeline and key APIs to ensure performance metrics (response time, throughput) are met.
  - **Acceptance Criteria:** Performance test results meet the specified KPIs (e.g., 30 min review time for 1000p doc, 5 docs/hour).
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Backend Logic, APIs
  - **Tags:** Testing, Performance
- [ ] **Conduct Security Vulnerability Scanning:** — Conduct automated security scans (SAST, DAST) and manual penetration testing to identify and remediate security vulnerabilities.
  - **Acceptance Criteria:** Critical and high-severity vulnerabilities are identified and addressed.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** All features
  - **Tags:** Testing, Security

## Phase 11: Documentation
### 11.1 Project & User Documentation
- [ ] **Update Project `README.md`:** — Ensure the main `README.md` for both frontend and backend projects are up-to-date with setup, build, run, and testing instructions.
  - **Acceptance Criteria:** `README.md`s are clear, concise, and accurate for new developers.
  - **Priority:** P0
  - **Effort:** Low
  - **Dependencies:** Project Setup
  - **Tags:** Documentation, Project
- [ ] **Generate API Documentation (Swagger/OpenAPI):** — Generate comprehensive API documentation for all backend endpoints.
  - **Acceptance Criteria:** API documentation is accessible, up-to-date, and accurately describes all endpoints, request/response schemas, and authentication.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Backend APIs
  - **Tags:** Documentation, API
- [ ] **Create User Manual/Guide:** — Develop a user-friendly guide for product developers and IT integrators covering document upload, review, decision-making, and guide management.
  - **Acceptance Criteria:** User manual clearly explains how to use all features and troubleshoot common issues.
  - **Priority:** P1
  - **Effort:** Medium
  - **Dependencies:** All Frontend features
  - **Tags:** Documentation, User

## Phase 12: DevOps & Deployment
### 12.1 CI/CD & Monitoring
- [ ] **Implement CI/CD Pipeline:** — Set up a CI/CD pipeline (e.g., Jenkins, GitLab CI/CD, GitHub Actions) for automated building, testing, and deployment to staging/production environments.
  - **Acceptance Criteria:** Code pushes trigger automated builds, tests run, and successful builds are deployed.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Docker configuration, Testing
  - **Tags:** DevOps, CI/CD
- [ ] **Configure Monitoring (Prometheus & Grafana):** — Set up Prometheus to collect metrics from backend services and Grafana to visualize them. Define key dashboards for system health and performance.
  - **Acceptance Criteria:** Metrics are collected and dashboards display real-time system status.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Backend services
  - **Tags:** DevOps, Monitoring
- [ ] **Configure Logging (ELK Stack):** — Implement centralized logging using ELK Stack (Elasticsearch, Logstash, Kibana) for all backend services.
  - **Acceptance Criteria:** All service logs are aggregated, searchable, and viewable in Kibana.
  - **Priority:** P0
  - **Effort:** High
  - **Dependencies:** Backend services
  - **Tags:** DevOps, Logging
- [ ] **Implement Alerting:** — Configure alerts (e.g., via Prometheus Alertmanager, PagerDuty, Slack) for critical system events (e.g., service downtime, high error rates, performance degradation).
  - **Acceptance Criteria:** Alerts are triggered and delivered to the appropriate channels when thresholds are breached.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Monitoring
  - **Tags:** DevOps, Alerting
- [ ] **Implement Automated Rollback:** — Configure the deployment pipeline to automatically roll back to the previous stable version in case of deployment failure or detected issues post-deployment.
  - **Acceptance Criteria:** Failed deployments automatically revert to the last working state.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** CI/CD Pipeline
  - **Tags:** DevOps, Deployment

## Phase 13: Polish & Launch Preparation
### 13.1 User Experience & Final Checks
- [ ] **Refine UI/UX based on Feedback:** — Conduct internal user acceptance testing (UAT) and gather feedback to make final UI/UX adjustments and improvements.
  - **Acceptance Criteria:** Key user feedback is addressed, and the UI/UX is intuitive and polished.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** All Frontend features
  - **Tags:** UI/UX, Polish
- [ ] **Optimize Frontend Performance:** — Implement techniques like code splitting, lazy loading, image optimization, and caching to improve frontend load times and responsiveness.
  - **Acceptance Criteria:** Frontend performance metrics (e.g., Lighthouse scores) meet targets.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** Frontend project
  - **Tags:** Frontend, Performance, Optimization
- [ ] **Implement Web Accessibility (WCAG 2.1 AA):** — Ensure the frontend meets WCAG 2.1 AA accessibility standards for all users.
  - **Acceptance Criteria:** All critical accessibility guidelines are met, and the application is navigable and usable by assistive technologies.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** All Frontend features
  - **Tags:** Accessibility, UI/UX
- [ ] **Prepare for Production Deployment:** — Finalize environment configurations (e.g., secrets management, database connections), scale resources, and perform a final pre-launch checklist.
  - **Acceptance Criteria:** All production environment settings are correct and secure.
  - **Priority:** P0
  - **Effort:** Medium
  - **Dependencies:** All features, DevOps
  - **Tags:** Deployment, Production

## Phase 14: Post-Launch
### 14.1 Continuous Improvement
- [ ] **Monitor Production System Health:** — Continuously monitor system performance, logs, and alerts in the production environment.
  - **Acceptance Criteria:** System operates stably, and any issues are detected and addressed promptly.
  - **Priority:** P0
  - **Effort:** Ongoing
  - **Dependencies:** Monitoring, Logging, Alerting
  - **Tags:** DevOps, Maintenance
- [ ] **Gather User Feedback & Iteration:** — Collect feedback from live users and plan for future iterations and feature enhancements based on real-world usage.
  - **Acceptance Criteria:** A feedback mechanism is in place, and a backlog of future improvements is maintained.
  - **Priority:** P0
  - **Effort:** Ongoing
  - **Dependencies:** Product Owner
  - **Tags:** Product, Iteration
- [ ] **Regular Standard Guide Updates:** — Establish a process for regular updates of standard guide rules by administrators to reflect changing regulations or internal policies.
  - **Acceptance Criteria:** Guide rules are kept current and effective.
  - **Priority:** P0
  - **Effort:** Ongoing
  - **Dependencies:** Standard Guide Management Page
  - **Tags:** Maintenance, Guide