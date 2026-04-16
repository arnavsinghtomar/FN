import math

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.dependencies import get_current_user, require_role
from app.core.exceptions import NotFoundError, ForbiddenError
from app.db.session import get_db
from app.models.user import User
from app.models.service import Service, ServiceTier
from app.schemas.service import (
    ServiceCreate,
    ServiceUpdate,
    ServiceResponse,
    ServiceListItem,
    PaginatedServices,
    TierResponse,
    SellerBrief,
)

router = APIRouter(prefix="/services", tags=["Services"])


@router.post("", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
async def create_service(
    data: ServiceCreate,
    user: User = Depends(require_role("seller")),
    db: AsyncSession = Depends(get_db),
):
    service = Service(
        seller_id=user.id,
        title=data.title,
        category=data.category,
        subcategory=data.subcategory,
        description=data.description,
        base_price=data.base_price,
        pricing_model=data.pricing_model,
        timeline_min_days=data.timeline_min_days,
        timeline_max_days=data.timeline_max_days,
        regions=data.regions,
        certifications=data.certifications,
        default_liability=data.default_liability,
        default_termination=data.default_termination,
    )
    db.add(service)
    await db.flush()

    for tier in data.tiers:
        db.add(ServiceTier(
            service_id=service.id,
            name=tier.name,
            price=tier.price,
            description=tier.description,
        ))

    await db.commit()
    await db.refresh(service)

    return _service_response(service)


@router.get("", response_model=PaginatedServices)
async def list_services(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    region: str | None = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Service).where(Service.is_active == True).options(selectinload(Service.seller), selectinload(Service.tiers))

    if category:
        query = query.where(Service.category == category)
    if min_price is not None:
        query = query.where(Service.base_price >= min_price)
    if max_price is not None:
        query = query.where(Service.base_price <= max_price)
    if region:
        query = query.where(Service.regions.any(region))
    if search:
        query = query.where(Service.title.ilike(f"%{search}%") | Service.description.ilike(f"%{search}%"))

    # Count
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    # Paginate
    query = query.offset((page - 1) * limit).limit(limit).order_by(Service.created_at.desc())
    result = await db.execute(query)
    services = result.scalars().all()

    return PaginatedServices(
        items=[_service_list_item(s) for s in services],
        total=total,
        page=page,
        pages=math.ceil(total / limit) if total else 0,
    )


@router.get("/me", response_model=PaginatedServices)
async def list_my_services(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(require_role("seller")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Service).where(Service.seller_id == user.id).options(selectinload(Service.tiers))

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    query = query.offset((page - 1) * limit).limit(limit).order_by(Service.created_at.desc())
    result = await db.execute(query)
    services = result.scalars().all()

    return PaginatedServices(
        items=[_service_list_item(s) for s in services],
        total=total,
        page=page,
        pages=math.ceil(total / limit) if total else 0,
    )


@router.get("/seller/{seller_id}")
async def get_seller_profile(
    seller_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get seller company profile with all their services."""
    result = await db.execute(select(User).where(User.id == seller_id, User.role == "seller"))
    seller = result.scalar_one_or_none()
    if not seller:
        raise NotFoundError("Seller not found")

    svc_result = await db.execute(
        select(Service).where(Service.seller_id == seller.id, Service.is_active == True)
        .options(selectinload(Service.tiers))
        .order_by(Service.created_at.desc())
    )
    services = svc_result.scalars().all()

    return {
        "seller": {
            "id": str(seller.id),
            "name": seller.name,
            "company_name": seller.company_name,
            "industry": seller.industry,
            "bio": seller.bio,
            "company_description": seller.company_description,
            "company_website": seller.company_website,
            "team_size": seller.team_size,
            "founded_year": seller.founded_year,
            "headquarters": seller.headquarters,
            "avg_response_hours": seller.avg_response_hours,
            "total_deals_completed": seller.total_deals_completed,
            "average_rating": seller.average_rating,
            "created_at": seller.created_at.isoformat(),
        },
        "services": [_service_response(s) for s in services],
    }


@router.get("/{service_id}", response_model=ServiceResponse)
async def get_service(
    service_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Service).where(Service.id == service_id).options(selectinload(Service.tiers))
    )
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundError("Service not found")
    return _service_response(service)


@router.put("/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: str,
    data: ServiceUpdate,
    user: User = Depends(require_role("seller")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Service).where(Service.id == service_id).options(selectinload(Service.tiers))
    )
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundError("Service not found")
    if service.seller_id != user.id:
        raise ForbiddenError("You don't own this service")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(service, field, value)

    await db.commit()
    await db.refresh(service)
    return _service_response(service)


@router.delete("/{service_id}")
async def deactivate_service(
    service_id: str,
    user: User = Depends(require_role("seller")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Service).where(Service.id == service_id))
    service = result.scalar_one_or_none()
    if not service:
        raise NotFoundError("Service not found")
    if service.seller_id != user.id:
        raise ForbiddenError("You don't own this service")

    service.is_active = False
    await db.commit()
    return {"message": "Service deactivated"}


# ── helpers ───────────────────────────────────────────────

def _service_response(s: Service) -> ServiceResponse:
    return ServiceResponse(
        id=str(s.id),
        seller_id=str(s.seller_id),
        title=s.title,
        category=s.category,
        subcategory=s.subcategory,
        description=s.description,
        base_price=s.base_price,
        pricing_model=s.pricing_model,
        timeline_min_days=s.timeline_min_days,
        timeline_max_days=s.timeline_max_days,
        regions=s.regions or [],
        certifications=s.certifications or [],
        is_active=s.is_active,
        tiers=[TierResponse(id=str(t.id), name=t.name, price=t.price, description=t.description) for t in (s.tiers or [])],
        created_at=s.created_at,
    )


def _service_list_item(s: Service) -> ServiceListItem:
    seller = None
    if hasattr(s, "seller") and s.seller:
        seller = SellerBrief(id=str(s.seller.id), company_name=s.seller.company_name, name=s.seller.name)
    return ServiceListItem(
        id=str(s.id),
        title=s.title,
        category=s.category,
        subcategory=s.subcategory,
        base_price=s.base_price,
        pricing_model=s.pricing_model,
        regions=s.regions or [],
        certifications=s.certifications or [],
        is_active=s.is_active,
        seller=seller,
        created_at=s.created_at,
    )
