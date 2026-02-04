"""Review results API endpoints."""
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func

from app.api.deps import CurrentUser, DBSession
from app.models.models import Document, ReviewResult, UserDecision
from app.schemas.schemas import (
    ReviewDecisionRequest,
    ReviewResultResponse,
    ReviewSummary,
    LocationInfo,
)

router = APIRouter(prefix="/documents/{document_id}/review-results", tags=["reviews"])


@router.get(
    "",
    response_model=list[ReviewResultResponse],
    summary="Get review results for a document",
)
async def get_review_results(
    document_id: str,
    current_user: CurrentUser,
    db: DBSession,
    decision_filter: UserDecision | None = None,
) -> list[ReviewResultResponse]:
    """Get all review results (violations) for a document."""
    # Check document access
    doc_result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = doc_result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Build query
    query = select(ReviewResult).where(ReviewResult.document_id == document_id)
    if decision_filter:
        query = query.where(ReviewResult.user_decision == decision_filter)
    query = query.order_by(ReviewResult.created_at)
    
    result = await db.execute(query)
    reviews = result.scalars().all()
    
    return [
        ReviewResultResponse(
            id=review.id,
            document_id=review.document_id,
            violation_type=review.violation_type,
            violated_text=review.violated_text,
            suggested_fix=review.suggested_fix,
            location=LocationInfo(**review.location),
            review_comment=review.review_comment,
            user_decision=review.user_decision,
            similarity_score=review.similarity_score,
            created_at=review.created_at,
        )
        for review in reviews
    ]


@router.get(
    "/summary",
    response_model=ReviewSummary,
    summary="Get review results summary",
)
async def get_review_summary(
    document_id: str,
    current_user: CurrentUser,
    db: DBSession,
) -> ReviewSummary:
    """Get summary statistics of review results."""
    # Check document access
    doc_result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = doc_result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Get counts
    result = await db.execute(
        select(ReviewResult).where(ReviewResult.document_id == document_id)
    )
    reviews = list(result.scalars().all())
    
    total = len(reviews)
    pending = sum(1 for r in reviews if r.user_decision == UserDecision.PENDING)
    approved = sum(1 for r in reviews if r.user_decision == UserDecision.APPROVE)
    rejected = sum(1 for r in reviews if r.user_decision == UserDecision.REJECT)
    
    by_type: dict[str, int] = {}
    for review in reviews:
        type_name = review.violation_type.value
        by_type[type_name] = by_type.get(type_name, 0) + 1
    
    return ReviewSummary(
        total_violations=total,
        pending_count=pending,
        approved_count=approved,
        rejected_count=rejected,
        by_type=by_type,
    )


@router.post(
    "/decide",
    response_model=dict,
    summary="Submit decisions for review results",
)
async def submit_decisions(
    document_id: str,
    decisions: ReviewDecisionRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Submit user decisions (approve/reject) for review results."""
    # Check document access
    doc_result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = doc_result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Process decisions
    updated_count = 0
    not_found = []
    
    for decision in decisions.decisions:
        result = await db.execute(
            select(ReviewResult).where(
                ReviewResult.id == decision.violation_id,
                ReviewResult.document_id == document_id,
            )
        )
        review = result.scalar_one_or_none()
        
        if review:
            review.user_decision = decision.decision
            updated_count += 1
        else:
            not_found.append(decision.violation_id)
    
    await db.flush()
    
    response = {
        "updated_count": updated_count,
        "message": f"Successfully updated {updated_count} decisions",
    }
    
    if not_found:
        response["not_found"] = not_found
        response["message"] += f". {len(not_found)} violation(s) not found."
    
    return response


@router.post(
    "/decide-all",
    response_model=dict,
    summary="Approve or reject all pending results",
)
async def decide_all(
    document_id: str,
    decision: UserDecision,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Apply a decision to all pending review results."""
    # Check document access
    doc_result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = doc_result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    if decision == UserDecision.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot set decision to PENDING",
        )
    
    # Update all pending
    result = await db.execute(
        select(ReviewResult).where(
            ReviewResult.document_id == document_id,
            ReviewResult.user_decision == UserDecision.PENDING,
        )
    )
    reviews = list(result.scalars().all())
    
    for review in reviews:
        review.user_decision = decision
    
    await db.flush()
    
    return {
        "updated_count": len(reviews),
        "decision": decision.value,
        "message": f"Applied '{decision.value}' to {len(reviews)} pending violation(s)",
    }
