from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import logging

from app.api.dependencies import get_current_user
from app.core.exceptions import NotFoundError, ForbiddenError, InvalidStateTransition
from app.db.session import get_db
from app.models.user import User
from app.models.service import Service
from app.models.requirement import Requirement
from app.models.proposal import Proposal, ProposalVersion
from app.ai.negotiation_advisor import analyze_proposal
from app.schemas.negotiation import NegotiationAnalysis
from app.schemas.proposal import (
    ProposalCreate,
    CounterProposalRequest,
    RejectRequest,
    EscalateRequest,
    ProposalResponse,
    ProposalListItem,
    VersionBrief,
)

router = APIRouter(prefix="/proposals", tags=["Proposals"])

TRANSITIONS = {
    "DRAFT": ["PROPOSAL_SENT"],
    "PROPOSAL_SENT": ["COUNTERED", "ACCEPTED", "REJECTED", "ESCALATED"],
    "COUNTERED": ["COUNTERED", "ACCEPTED", "REJECTED", "ESCALATED"],
    "ACCEPTED": ["SIGNED"],
    "ESCALATED": ["ACCEPTED", "REJECTED"],
    "SIGNED": ["CLOSED"],
}


def _validate_transition(current: str, target: str):
    if target not in TRANSITIONS.get(current, []):
        raise InvalidStateTransition(f"Cannot transition from {current} to {target}")


# ── Create proposal (buyer) ──────────────────────────────

@router.post("", response_model=ProposalResponse, status_code=status.HTTP_201_CREATED)
async def create_proposal(
    data: ProposalCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if user.role != "buyer":
        raise ForbiddenError("Only buyers can create proposals")

    # Validate requirement ownership
    req_result = await db.execute(select(Requirement).where(Requirement.id == data.requirement_id))
    req = req_result.scalar_one_or_none()
    if not req or req.buyer_id != user.id:
        raise NotFoundError("Requirement not found")

    # Validate service
    svc_result = await db.execute(select(Service).where(Service.id == data.service_id, Service.is_active == True))
    svc = svc_result.scalar_one_or_none()
    if not svc:
        raise NotFoundError("Service not found")

    proposal = Proposal(
        requirement_id=req.id,
        service_id=svc.id,
        buyer_id=user.id,
        seller_id=svc.seller_id,
        status="DRAFT",
        current_version=1,
    )
    db.add(proposal)
    await db.flush()

    version = ProposalVersion(
        proposal_id=proposal.id,
        version_number=1,
        proposed_by=user.id,
        price=data.proposed_price,
        timeline_days=data.timeline_days,
        payment_terms=data.payment_terms,
        liability_clause=data.liability_clause,
        termination_clause=data.termination_clause,
        special_terms=data.special_terms,
    )
    db.add(version)
    await db.commit()

    return await _load_proposal_response(proposal.id, db)


# ── Send proposal ────────────────────────────────────────

@router.post("/{proposal_id}/send", response_model=ProposalResponse)
async def send_proposal(
    proposal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    proposal = await _get_proposal(proposal_id, db)
    if proposal.buyer_id != user.id:
        raise ForbiddenError("Only the buyer can send this proposal")
    _validate_transition(proposal.status, "PROPOSAL_SENT")

    proposal.status = "PROPOSAL_SENT"
    await db.commit()

    # Auto-run AI analysis on v1
    v1 = next((v for v in proposal.versions if v.version_number == 1), None)
    if v1:
        await _run_ai_analysis(v1, proposal, db)

    return await _load_proposal_response(proposal.id, db)


# ── Counter-proposal ─────────────────────────────────────

@router.post("/{proposal_id}/counter", response_model=ProposalResponse)
async def counter_proposal(
    proposal_id: str,
    data: CounterProposalRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    proposal = await _get_proposal(proposal_id, db)

    if user.id not in (proposal.buyer_id, proposal.seller_id):
        raise ForbiddenError("Not a party to this proposal")

    _validate_transition(proposal.status, "COUNTERED")

    # Check round limit
    if proposal.current_version >= proposal.max_rounds:
        raise InvalidStateTransition(f"Max negotiation rounds ({proposal.max_rounds}) reached")

    new_version_num = proposal.current_version + 1

    # Compute diff from previous version
    prev_version = None
    for v in proposal.versions:
        if v.version_number == proposal.current_version:
            prev_version = v
            break

    diff = {}
    if prev_version:
        for field in ["price", "timeline_days", "payment_terms", "liability_clause", "termination_clause", "special_terms"]:
            old_val = getattr(prev_version, field) if field != "price" else prev_version.price
            new_val = getattr(data, f"proposed_{field}" if field == "price" else field, getattr(data, field, None))
            if field == "price":
                new_val = data.proposed_price
            if old_val != new_val:
                diff[field] = {"old": old_val, "new": new_val}

    version = ProposalVersion(
        proposal_id=proposal.id,
        version_number=new_version_num,
        proposed_by=user.id,
        price=data.proposed_price,
        timeline_days=data.timeline_days,
        payment_terms=data.payment_terms,
        liability_clause=data.liability_clause,
        termination_clause=data.termination_clause,
        special_terms=data.special_terms,
        diff_from_previous=diff if diff else None,
    )
    db.add(version)

    proposal.status = "COUNTERED"
    proposal.current_version = new_version_num
    await db.commit()

    # Auto-run AI analysis on the new version
    await _run_ai_analysis(version, proposal, db)

    return await _load_proposal_response(proposal.id, db)


# ── Accept ────────────────────────────────────────────────

@router.post("/{proposal_id}/accept", response_model=ProposalResponse)
async def accept_proposal(
    proposal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    proposal = await _get_proposal(proposal_id, db)

    if user.id not in (proposal.buyer_id, proposal.seller_id):
        raise ForbiddenError("Not a party to this proposal")

    _validate_transition(proposal.status, "ACCEPTED")
    proposal.status = "ACCEPTED"
    await db.commit()

    return await _load_proposal_response(proposal.id, db)


# ── Reject ────────────────────────────────────────────────

@router.post("/{proposal_id}/reject", response_model=ProposalResponse)
async def reject_proposal(
    proposal_id: str,
    data: RejectRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    proposal = await _get_proposal(proposal_id, db)

    if user.id not in (proposal.buyer_id, proposal.seller_id):
        raise ForbiddenError("Not a party to this proposal")

    _validate_transition(proposal.status, "REJECTED")
    proposal.status = "REJECTED"
    proposal.rejection_reason = data.reason
    await db.commit()

    return await _load_proposal_response(proposal.id, db)


# ── Escalate ──────────────────────────────────────────────

@router.post("/{proposal_id}/escalate", response_model=ProposalResponse)
async def escalate_proposal(
    proposal_id: str,
    data: EscalateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    proposal = await _get_proposal(proposal_id, db)

    if user.id not in (proposal.buyer_id, proposal.seller_id):
        raise ForbiddenError("Not a party to this proposal")

    _validate_transition(proposal.status, "ESCALATED")
    proposal.status = "ESCALATED"
    proposal.escalation_reason = data.reason
    await db.commit()

    return await _load_proposal_response(proposal.id, db)


# ── List proposals ────────────────────────────────────────

@router.get("", response_model=list[ProposalListItem])
async def list_proposals(
    status_filter: str | None = Query(None, alias="status"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Proposal)
        .where(or_(Proposal.buyer_id == user.id, Proposal.seller_id == user.id))
        .options(selectinload(Proposal.service), selectinload(Proposal.buyer), selectinload(Proposal.seller), selectinload(Proposal.versions))
    )
    if status_filter:
        query = query.where(Proposal.status == status_filter)
    query = query.order_by(Proposal.updated_at.desc())

    result = await db.execute(query)
    proposals = result.scalars().all()

    items = []
    for p in proposals:
        counterpart = p.seller if p.buyer_id == user.id else p.buyer
        latest_version = max(p.versions, key=lambda v: v.version_number, default=None)
        items.append(ProposalListItem(
            id=str(p.id),
            service_title=p.service.title if p.service else "Unknown",
            counterpart_name=counterpart.company_name if counterpart else "Unknown",
            status=p.status,
            current_version=p.current_version,
            price=latest_version.price if latest_version else None,
            created_at=p.created_at,
            updated_at=p.updated_at,
        ))

    return items


# ── Get proposal detail ───────────────────────────────────

@router.get("/{proposal_id}", response_model=ProposalResponse)
async def get_proposal(
    proposal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    proposal = await _get_proposal(proposal_id, db)
    if user.id not in (proposal.buyer_id, proposal.seller_id) and user.role != "admin":
        raise ForbiddenError("Not authorized to view this proposal")
    return await _load_proposal_response(proposal.id, db)


# ── AI Analysis endpoint ──────────────────────────────────

@router.get("/{proposal_id}/analysis", response_model=NegotiationAnalysis)
async def get_proposal_analysis(
    proposal_id: str,
    version: int | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get AI negotiation analysis for a specific proposal version."""
    proposal = await _get_proposal(proposal_id, db)

    if user.id not in (proposal.buyer_id, proposal.seller_id) and user.role != "admin":
        raise ForbiddenError("Not authorized")

    # Find the requested version (or latest)
    target_version = version or proposal.current_version
    pv = None
    for v in proposal.versions:
        if v.version_number == target_version:
            pv = v
            break
    if not pv:
        raise NotFoundError(f"Version {target_version} not found")

    # If we already have cached analysis, return it
    if pv.ai_analysis:
        return NegotiationAnalysis(**pv.ai_analysis)

    # Otherwise run analysis
    analysis = await _run_ai_analysis(pv, proposal, db)
    return NegotiationAnalysis(**analysis)


# ── Helpers ───────────────────────────────────────────────

logger = logging.getLogger(__name__)


async def _run_ai_analysis(version: ProposalVersion, proposal: Proposal, db: AsyncSession) -> dict:
    """Run AI negotiation analysis on a proposal version and cache the result."""
    # Fetch service and requirement for context
    svc_result = await db.execute(select(Service).where(Service.id == proposal.service_id))
    svc = svc_result.scalar_one_or_none()

    req_result = await db.execute(select(Requirement).where(Requirement.id == proposal.requirement_id))
    req = req_result.scalar_one_or_none()

    try:
        analysis = await analyze_proposal(
            price=version.price,
            timeline_days=version.timeline_days,
            payment_terms=version.payment_terms,
            liability_clause=version.liability_clause,
            termination_clause=version.termination_clause,
            special_terms=version.special_terms,
            service_base_price=svc.base_price if svc else version.price,
            budget_min=req.budget_min if req else None,
            budget_max=req.budget_max if req else None,
        )

        # Cache on the version
        version.ai_risk_score = analysis.get("risk_score", 0)
        version.ai_recommendation = analysis.get("recommendation", "NEGOTIATE")
        version.ai_analysis = analysis
        await db.commit()

        return analysis
    except Exception as e:
        logger.warning(f"AI analysis failed: {e}")
        # Return a fallback analysis
        return {
            "risk_score": 50,
            "risk_level": "medium",
            "clause_scores": {},
            "red_flags": [],
            "margin_score": 0,
            "margin_assessment": "unknown",
            "recommendation": "NEGOTIATE",
            "suggested_actions": ["AI analysis unavailable. Manual review recommended."],
            "justification": "Could not complete automated analysis.",
        }


async def _get_proposal(proposal_id: str, db: AsyncSession) -> Proposal:
    result = await db.execute(
        select(Proposal).where(Proposal.id == proposal_id).options(selectinload(Proposal.versions))
    )
    proposal = result.scalar_one_or_none()
    if not proposal:
        raise NotFoundError("Proposal not found")
    return proposal


async def _load_proposal_response(proposal_id, db: AsyncSession) -> ProposalResponse:
    result = await db.execute(
        select(Proposal).where(Proposal.id == proposal_id).options(selectinload(Proposal.versions))
    )
    p = result.scalar_one()

    versions = sorted(p.versions, key=lambda v: v.version_number)

    return ProposalResponse(
        id=str(p.id),
        requirement_id=str(p.requirement_id),
        service_id=str(p.service_id),
        buyer_id=str(p.buyer_id),
        seller_id=str(p.seller_id),
        status=p.status,
        current_version=p.current_version,
        max_rounds=p.max_rounds,
        rounds_remaining=p.max_rounds - p.current_version,
        rejection_reason=p.rejection_reason,
        escalation_reason=p.escalation_reason,
        versions=[
            VersionBrief(
                version=v.version_number,
                proposed_by=str(v.proposed_by),
                price=v.price,
                timeline_days=v.timeline_days,
                payment_terms=v.payment_terms,
                created_at=v.created_at,
            )
            for v in versions
        ],
        created_at=p.created_at,
        updated_at=p.updated_at,
    )
