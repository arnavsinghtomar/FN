from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.dependencies import require_role
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.user import User
from app.models.requirement import Requirement
from app.models.service import Service
from app.schemas.matching import MatchResponse, MatchResult, MatchScores
from app.schemas.service import SellerBrief

router = APIRouter(prefix="/matching", tags=["Matching"])

# Scoring weights
W_PRICE = 0.30
W_CATEGORY = 0.35
W_REGION = 0.20
W_CERT = 0.15


@router.get("/{requirement_id}", response_model=MatchResponse)
async def get_matches(
    requirement_id: str,
    limit: int = Query(10, ge=1, le=20),
    user: User = Depends(require_role("buyer")),
    db: AsyncSession = Depends(get_db),
):
    # Fetch requirement
    result = await db.execute(
        select(Requirement).where(Requirement.id == requirement_id, Requirement.buyer_id == user.id)
    )
    req = result.scalar_one_or_none()
    if not req:
        raise NotFoundError("Requirement not found")

    # Fetch active services
    query = select(Service).where(Service.is_active == True).options(selectinload(Service.seller))

    # Layer A: rule-based filter
    if req.category:
        query = query.where(Service.category == req.category)

    if req.budget_max:
        query = query.where(Service.base_price <= req.budget_max * 1.1)

    svc_result = await db.execute(query)
    candidates = svc_result.scalars().all()

    if not candidates:
        # Update status
        req.status = "matched"
        await db.commit()
        return MatchResponse(requirement_id=str(req.id), total_matches=0, matches=[])

    # Layer B + C: score each candidate
    scored: list[tuple[Service, MatchScores]] = []

    for svc in candidates:
        price_fit = _price_fit(req.budget_min, req.budget_max, svc.base_price)
        category_match = 1.0 if req.category and svc.category.lower() == req.category.lower() else 0.0
        region_match = _region_match(req.geographic_constraint, svc.regions)
        cert_match = _certification_match(req.compliance_requirements, svc.certifications)

        composite = (
            W_PRICE * price_fit
            + W_CATEGORY * category_match
            + W_REGION * region_match
            + W_CERT * cert_match
        )

        scores = MatchScores(
            composite=round(composite, 4),
            price_fit=round(price_fit, 4),
            category_match=round(category_match, 4),
            region_match=round(region_match, 4),
            certification_match=round(cert_match, 4),
        )
        scored.append((svc, scores))

    # Sort descending by composite
    scored.sort(key=lambda x: x[1].composite, reverse=True)
    scored = scored[:limit]

    matches = []
    for rank, (svc, scores) in enumerate(scored, 1):
        seller = None
        if svc.seller:
            seller = SellerBrief(id=str(svc.seller.id), company_name=svc.seller.company_name, name=svc.seller.name)
        matches.append(MatchResult(
            rank=rank,
            service_id=str(svc.id),
            title=svc.title,
            category=svc.category,
            base_price=svc.base_price,
            pricing_model=svc.pricing_model,
            regions=svc.regions or [],
            certifications=svc.certifications or [],
            seller=seller,
            scores=scores,
            match_percentage=int(scores.composite * 100),
        ))

    # Mark requirement as matched
    req.status = "matched"
    await db.commit()

    return MatchResponse(
        requirement_id=str(req.id),
        total_matches=len(matches),
        matches=matches,
    )


def _price_fit(budget_min: float | None, budget_max: float | None, service_price: float) -> float:
    if not budget_max:
        return 0.5  # neutral if no budget specified

    if budget_min and budget_max:
        midpoint = (budget_min + budget_max) / 2
        budget_range = budget_max - budget_min
        if budget_range == 0:
            return 1.0 if service_price == budget_max else 0.0
        return max(0.0, 1.0 - abs(service_price - midpoint) / budget_range)

    # Only max specified
    if service_price <= budget_max:
        return 1.0 - (service_price / budget_max) * 0.3  # slight preference for cheaper
    return max(0.0, 1.0 - (service_price - budget_max) / budget_max)


def _region_match(constraint: str | None, service_regions: list[str] | None) -> float:
    if not constraint:
        return 1.0  # no constraint = all match
    if not service_regions:
        return 0.0
    constraint_lower = constraint.lower()
    for r in service_regions:
        if constraint_lower in r.lower() or r.lower() in constraint_lower:
            return 1.0
    return 0.0


def _certification_match(required: list[str] | None, service_certs: list[str] | None) -> float:
    if not required:
        return 1.0
    if not service_certs:
        return 0.0
    required_lower = {c.lower() for c in required}
    service_lower = {c.lower() for c in service_certs}
    matched = required_lower & service_lower
    return len(matched) / len(required_lower)
