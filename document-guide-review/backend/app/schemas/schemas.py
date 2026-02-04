"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# Enums
class DocumentStatus(str, Enum):
    UPLOADING = "UPLOADING"
    PARSING = "PARSING"
    REVIEWING = "REVIEWING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class GuideType(str, Enum):
    PATTERN = "PATTERN"
    EXPRESSION = "EXPRESSION"
    CODE_MAPPING = "CODE_MAPPING"
    FORBIDDEN_PHRASE = "FORBIDDEN_PHRASE"


class ViolationType(str, Enum):
    PATTERN = "PATTERN"
    EXPRESSION = "EXPRESSION"
    CODE_MAPPING = "CODE_MAPPING"
    FORBIDDEN_PHRASE = "FORBIDDEN_PHRASE"


class UserDecision(str, Enum):
    PENDING = "PENDING"
    APPROVE = "APPROVE"
    REJECT = "REJECT"


# Base Schemas
class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Document Schemas
class DocumentBase(BaseSchema):
    original_filename: str


class DocumentCreate(DocumentBase):
    pass


class DocumentStatusResponse(BaseSchema):
    id: str
    status: DocumentStatus
    original_filename: str
    upload_time: datetime
    review_start_time: datetime | None = None
    review_end_time: datetime | None = None
    error_message: str | None = None


class DocumentResponse(DocumentStatusResponse):
    storage_path: str | None = None
    markdown_path: str | None = None
    converted_path: str | None = None
    file_size_bytes: int | None = None
    page_count: int | None = None


class DocumentUploadResponse(BaseSchema):
    id: str
    status: DocumentStatus
    message: str


# Review Result Schemas
class LocationInfo(BaseSchema):
    page: int = Field(ge=1)
    line_num: int = Field(ge=1)
    start_offset: int = Field(ge=0)
    end_offset: int = Field(ge=0)


class ReviewResultBase(BaseSchema):
    violation_type: ViolationType
    violated_text: str
    suggested_fix: str | None = None
    location: LocationInfo
    review_comment: str | None = None


class ReviewResultResponse(ReviewResultBase):
    id: str
    document_id: str
    user_decision: UserDecision
    similarity_score: float | None = None
    created_at: datetime


class ReviewDecision(BaseSchema):
    violation_id: str
    decision: UserDecision


class ReviewDecisionRequest(BaseSchema):
    decisions: list[ReviewDecision]


class ReviewSummary(BaseSchema):
    total_violations: int
    pending_count: int
    approved_count: int
    rejected_count: int
    by_type: dict[str, int]


# Guide Schemas
class GuideRuleContent(BaseSchema):
    """Dynamic rule content based on guide type."""
    # For PATTERN
    regex: str | None = None
    pattern_text: str | None = None
    example: str | None = None
    
    # For EXPRESSION
    target: str | None = None
    standard_format: str | None = None
    
    # For FORBIDDEN_PHRASE
    phrase: str | None = None
    reason: str | None = None
    alternatives: list[str] | None = None


class GuideRuleBase(BaseSchema):
    rule_content: dict
    priority: int = 1
    is_active: bool = True


class GuideRuleCreate(GuideRuleBase):
    pass


class GuideRuleResponse(GuideRuleBase):
    id: str
    guide_id: str
    created_at: datetime


class GuideBase(BaseSchema):
    name: str = Field(max_length=200)
    description: str | None = None
    type: GuideType


class GuideCreate(GuideBase):
    rules: list[GuideRuleCreate] | None = None


class GuideUpdate(BaseSchema):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class GuideResponse(GuideBase):
    id: str
    version: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    rules: list[GuideRuleResponse] = []


class GuideListResponse(BaseSchema):
    id: str
    name: str
    type: GuideType
    version: int
    is_active: bool
    rule_count: int = 0


# User Schemas
class UserBase(BaseSchema):
    username: str = Field(max_length=100)
    email: str = Field(max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8)


class UserResponse(UserBase):
    id: str
    is_active: bool
    roles: list[str]
    created_at: datetime


class UserLogin(BaseSchema):
    username: str
    password: str


class Token(BaseSchema):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseSchema):
    sub: str
    roles: list[str] = []


# Error Response
class ErrorResponse(BaseSchema):
    timestamp: datetime
    status: int
    error: str
    message: str
    path: str
