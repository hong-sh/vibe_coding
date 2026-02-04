"""Guide management API endpoints."""
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func

from app.api.deps import AdminUser, CurrentUser, DBSession
from app.models.models import Guide, GuideRule
from app.schemas.schemas import (
    GuideCreate,
    GuideListResponse,
    GuideResponse,
    GuideRuleCreate,
    GuideRuleResponse,
    GuideUpdate,
)

router = APIRouter(prefix="/guides", tags=["guides"])


@router.get(
    "",
    response_model=list[GuideListResponse],
    summary="List all guides",
)
async def list_guides(
    current_user: CurrentUser,
    db: DBSession,
    include_inactive: bool = False,
) -> list[GuideListResponse]:
    """Get list of all standard guides."""
    query = select(
        Guide,
        func.count(GuideRule.id).label("rule_count")
    ).outerjoin(GuideRule).group_by(Guide.id)
    
    if not include_inactive:
        query = query.where(Guide.is_active == True)
    
    result = await db.execute(query)
    rows = result.all()
    
    return [
        GuideListResponse(
            id=guide.id,
            name=guide.name,
            type=guide.type,
            version=guide.version,
            is_active=guide.is_active,
            rule_count=rule_count,
        )
        for guide, rule_count in rows
    ]


@router.get(
    "/{guide_id}",
    response_model=GuideResponse,
    summary="Get guide details",
)
async def get_guide(
    guide_id: str,
    current_user: CurrentUser,
    db: DBSession,
) -> GuideResponse:
    """Get details of a specific guide including its rules."""
    result = await db.execute(
        select(Guide).where(Guide.id == guide_id)
    )
    guide = result.scalar_one_or_none()
    
    if not guide:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Guide {guide_id} not found",
        )
    
    # Load rules
    rules_result = await db.execute(
        select(GuideRule).where(GuideRule.guide_id == guide_id)
    )
    rules = list(rules_result.scalars().all())
    
    return GuideResponse(
        id=guide.id,
        name=guide.name,
        description=guide.description,
        type=guide.type,
        version=guide.version,
        is_active=guide.is_active,
        created_at=guide.created_at,
        updated_at=guide.updated_at,
        rules=[
            GuideRuleResponse(
                id=rule.id,
                guide_id=rule.guide_id,
                rule_content=rule.rule_content,
                priority=rule.priority,
                is_active=rule.is_active,
                created_at=rule.created_at,
            )
            for rule in rules
        ],
    )


@router.post(
    "",
    response_model=GuideResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new guide",
)
async def create_guide(
    guide_data: GuideCreate,
    admin_user: AdminUser,
    db: DBSession,
) -> GuideResponse:
    """Create a new standard guide with optional rules."""
    guide = Guide(
        name=guide_data.name,
        description=guide_data.description,
        type=guide_data.type,
    )
    db.add(guide)
    await db.flush()
    
    # Add rules if provided
    rules = []
    if guide_data.rules:
        for rule_data in guide_data.rules:
            rule = GuideRule(
                guide_id=guide.id,
                rule_content=rule_data.rule_content,
                priority=rule_data.priority,
                is_active=rule_data.is_active,
            )
            db.add(rule)
            rules.append(rule)
        await db.flush()
    
    return GuideResponse(
        id=guide.id,
        name=guide.name,
        description=guide.description,
        type=guide.type,
        version=guide.version,
        is_active=guide.is_active,
        created_at=guide.created_at,
        updated_at=guide.updated_at,
        rules=[
            GuideRuleResponse(
                id=rule.id,
                guide_id=rule.guide_id,
                rule_content=rule.rule_content,
                priority=rule.priority,
                is_active=rule.is_active,
                created_at=rule.created_at,
            )
            for rule in rules
        ],
    )


@router.put(
    "/{guide_id}",
    response_model=GuideResponse,
    summary="Update a guide",
)
async def update_guide(
    guide_id: str,
    guide_data: GuideUpdate,
    admin_user: AdminUser,
    db: DBSession,
) -> GuideResponse:
    """Update an existing guide."""
    result = await db.execute(
        select(Guide).where(Guide.id == guide_id)
    )
    guide = result.scalar_one_or_none()
    
    if not guide:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Guide {guide_id} not found",
        )
    
    # Update fields
    if guide_data.name is not None:
        guide.name = guide_data.name
    if guide_data.description is not None:
        guide.description = guide_data.description
    if guide_data.is_active is not None:
        guide.is_active = guide_data.is_active
    
    # Increment version on update
    guide.version += 1
    
    await db.flush()
    
    # Load rules
    rules_result = await db.execute(
        select(GuideRule).where(GuideRule.guide_id == guide_id)
    )
    rules = list(rules_result.scalars().all())
    
    return GuideResponse(
        id=guide.id,
        name=guide.name,
        description=guide.description,
        type=guide.type,
        version=guide.version,
        is_active=guide.is_active,
        created_at=guide.created_at,
        updated_at=guide.updated_at,
        rules=[
            GuideRuleResponse(
                id=rule.id,
                guide_id=rule.guide_id,
                rule_content=rule.rule_content,
                priority=rule.priority,
                is_active=rule.is_active,
                created_at=rule.created_at,
            )
            for rule in rules
        ],
    )


@router.delete(
    "/{guide_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a guide",
)
async def delete_guide(
    guide_id: str,
    admin_user: AdminUser,
    db: DBSession,
) -> None:
    """Delete a guide and all its rules."""
    result = await db.execute(
        select(Guide).where(Guide.id == guide_id)
    )
    guide = result.scalar_one_or_none()
    
    if not guide:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Guide {guide_id} not found",
        )
    
    # Delete rules first
    rules_result = await db.execute(
        select(GuideRule).where(GuideRule.guide_id == guide_id)
    )
    for rule in rules_result.scalars():
        await db.delete(rule)
    
    await db.delete(guide)
    await db.flush()


@router.post(
    "/{guide_id}/rules",
    response_model=GuideRuleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a rule to a guide",
)
async def add_guide_rule(
    guide_id: str,
    rule_data: GuideRuleCreate,
    admin_user: AdminUser,
    db: DBSession,
) -> GuideRuleResponse:
    """Add a new rule to an existing guide."""
    result = await db.execute(
        select(Guide).where(Guide.id == guide_id)
    )
    guide = result.scalar_one_or_none()
    
    if not guide:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Guide {guide_id} not found",
        )
    
    rule = GuideRule(
        guide_id=guide_id,
        rule_content=rule_data.rule_content,
        priority=rule_data.priority,
        is_active=rule_data.is_active,
    )
    db.add(rule)
    await db.flush()
    
    return GuideRuleResponse(
        id=rule.id,
        guide_id=rule.guide_id,
        rule_content=rule.rule_content,
        priority=rule.priority,
        is_active=rule.is_active,
        created_at=rule.created_at,
    )


@router.delete(
    "/{guide_id}/rules/{rule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a rule from a guide",
)
async def delete_guide_rule(
    guide_id: str,
    rule_id: str,
    admin_user: AdminUser,
    db: DBSession,
) -> None:
    """Delete a specific rule from a guide."""
    result = await db.execute(
        select(GuideRule).where(
            GuideRule.id == rule_id,
            GuideRule.guide_id == guide_id,
        )
    )
    rule = result.scalar_one_or_none()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule {rule_id} not found in guide {guide_id}",
        )
    
    await db.delete(rule)
    await db.flush()
