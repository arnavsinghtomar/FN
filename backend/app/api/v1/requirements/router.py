from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import require_role
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.user import User
from app.models.requirement import Requirement
from app.ai.requirement_agent import extract_requirement
from app.schemas.requirement import (
    ExtractRequest,
    ExtractResponse,
    RequirementSubmit,
    RequirementResponse,
    RequirementListItem,
)

router = APIRouter(prefix="/requirements", tags=["Requirements"])


@router.post("/extract", response_model=ExtractResponse)
async def extract_from_text(
    data: ExtractRequest,
    user: User = Depends(require_role("buyer")),
):
    """AI-powered extraction from natural language. Does NOT save to DB — buyer must confirm."""
    result = await extract_requirement(data.raw_text)
    return ExtractResponse(
        extracted=result.get("extracted", {}),
        confidence_scores=result.get("confidence_scores", {}),
        clarifying_questions=result.get("clarifying_questions", []),
    )


@router.post("", response_model=RequirementResponse, status_code=status.HTTP_201_CREATED)
async def submit_requirement(
    data: RequirementSubmit,
    user: User = Depends(require_role("buyer")),
    db: AsyncSession = Depends(get_db),
):
    """Submit finalized requirement (after buyer reviews AI extraction)."""
    req = Requirement(
        buyer_id=user.id,
        raw_text=data.raw_text,
        category=data.category,
        subcategory=data.subcategory,
        budget_min=data.budget_min,
        budget_max=data.budget_max,
        currency=data.currency,
        timeline_days=data.timeline_days,
        geographic_constraint=data.geographic_constraint,
        quality_expectations=data.quality_expectations,
        compliance_requirements=data.compliance_requirements,
        scale_description=data.scale_description,
        priority=data.priority,
        status="submitted",
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)

    return _requirement_response(req)


@router.get("", response_model=list[RequirementListItem])
async def list_requirements(
    status_filter: str | None = Query(None, alias="status"),
    user: User = Depends(require_role("buyer")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Requirement).where(Requirement.buyer_id == user.id)
    if status_filter:
        query = query.where(Requirement.status == status_filter)
    query = query.order_by(Requirement.created_at.desc())

    result = await db.execute(query)
    reqs = result.scalars().all()

    return [
        RequirementListItem(
            id=str(r.id),
            category=r.category,
            budget_max=r.budget_max,
            priority=r.priority,
            status=r.status,
            created_at=r.created_at,
        )
        for r in reqs
    ]


@router.get("/{requirement_id}", response_model=RequirementResponse)
async def get_requirement(
    requirement_id: str,
    user: User = Depends(require_role("buyer")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Requirement).where(Requirement.id == requirement_id, Requirement.buyer_id == user.id)
    )
    req = result.scalar_one_or_none()
    if not req:
        raise NotFoundError("Requirement not found")
    return _requirement_response(req)


def _requirement_response(r: Requirement) -> RequirementResponse:
    return RequirementResponse(
        id=str(r.id),
        buyer_id=str(r.buyer_id),
        raw_text=r.raw_text,
        category=r.category,
        subcategory=r.subcategory,
        budget_min=r.budget_min,
        budget_max=r.budget_max,
        currency=r.currency,
        timeline_days=r.timeline_days,
        geographic_constraint=r.geographic_constraint,
        quality_expectations=r.quality_expectations,
        compliance_requirements=r.compliance_requirements or [],
        scale_description=r.scale_description,
        priority=r.priority,
        confidence_scores=r.confidence_scores,
        status=r.status,
        created_at=r.created_at,
    )
