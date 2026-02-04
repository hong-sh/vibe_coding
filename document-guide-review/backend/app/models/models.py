"""SQLAlchemy database models."""
from datetime import datetime
from enum import Enum as PyEnum
from typing import Any
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all models."""
    
    type_annotation_map = {
        dict[str, Any]: JSONB,
    }


class DocumentStatus(str, PyEnum):
    """Document processing status."""
    UPLOADING = "UPLOADING"
    PARSING = "PARSING"
    REVIEWING = "REVIEWING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class GuideType(str, PyEnum):
    """Standard guide type."""
    PATTERN = "PATTERN"  # 패턴 준수
    EXPRESSION = "EXPRESSION"  # 표현 방식
    CODE_MAPPING = "CODE_MAPPING"  # 표준코드 매핑
    FORBIDDEN_PHRASE = "FORBIDDEN_PHRASE"  # 금지 표현


class ViolationType(str, PyEnum):
    """Review violation type."""
    PATTERN = "PATTERN"
    EXPRESSION = "EXPRESSION"
    CODE_MAPPING = "CODE_MAPPING"
    FORBIDDEN_PHRASE = "FORBIDDEN_PHRASE"


class UserDecision(str, PyEnum):
    """User decision on review result."""
    PENDING = "PENDING"
    APPROVE = "APPROVE"
    REJECT = "REJECT"


class User(Base):
    """User model."""
    
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    roles: Mapped[dict[str, Any]] = mapped_column(JSONB, default=lambda: {"roles": ["DEVELOPER"]})
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    documents: Mapped[list["Document"]] = relationship("Document", back_populates="user")


class Document(Base):
    """Document model for uploaded files."""
    
    __tablename__ = "documents"
    
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    storage_path: Mapped[str | None] = mapped_column(String(1000))
    markdown_path: Mapped[str | None] = mapped_column(String(1000))
    converted_path: Mapped[str | None] = mapped_column(String(1000))
    status: Mapped[DocumentStatus] = mapped_column(
        Enum(DocumentStatus), 
        default=DocumentStatus.UPLOADING,
        nullable=False
    )
    file_size_bytes: Mapped[int | None] = mapped_column(Integer)
    page_count: Mapped[int | None] = mapped_column(Integer)
    upload_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    review_start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    conversion_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="documents")
    review_results: Mapped[list["ReviewResult"]] = relationship("ReviewResult", back_populates="document")


class Guide(Base):
    """Standard guide model."""
    
    __tablename__ = "guides"
    
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    type: Mapped[GuideType] = mapped_column(Enum(GuideType), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    rules: Mapped[list["GuideRule"]] = relationship("GuideRule", back_populates="guide")


class GuideRule(Base):
    """Guide rule model for individual rules within a guide."""
    
    __tablename__ = "guide_rules"
    
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    guide_id: Mapped[str] = mapped_column(ForeignKey("guides.id"), nullable=False)
    rule_content: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    # rule_content structure:
    # - PATTERN: {"regex": "...", "pattern_text": "...", "example": "..."}
    # - EXPRESSION: {"target": "연령", "standard_format": "00세", "regex": "..."}
    # - CODE_MAPPING: {"original_term": "...", "standard_code": "...", "standard_name": "..."}
    # - FORBIDDEN_PHRASE: {"phrase": "...", "reason": "...", "alternatives": [...]}
    priority: Mapped[int] = mapped_column(Integer, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    guide: Mapped["Guide"] = relationship("Guide", back_populates="rules")


class ReviewResult(Base):
    """Review result model for violations found in documents."""
    
    __tablename__ = "review_results"
    
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id"), nullable=False)
    guide_rule_id: Mapped[str | None] = mapped_column(ForeignKey("guide_rules.id"))
    violation_type: Mapped[ViolationType] = mapped_column(Enum(ViolationType), nullable=False)
    violated_text: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_fix: Mapped[str | None] = mapped_column(Text)
    location: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    # location structure: {"page": int, "line_num": int, "start_offset": int, "end_offset": int}
    review_comment: Mapped[str | None] = mapped_column(Text)
    similarity_score: Mapped[float | None] = mapped_column()
    user_decision: Mapped[UserDecision] = mapped_column(
        Enum(UserDecision),
        default=UserDecision.PENDING,
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    document: Mapped["Document"] = relationship("Document", back_populates="review_results")


class CodeMapping(Base):
    """Code mapping model for standard code references."""
    
    __tablename__ = "code_mappings"
    
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    original_term: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    standard_code: Mapped[str] = mapped_column(String(50), nullable=False)
    standard_name: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100))  # 질병, 수술, 행위 등
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
