from datetime import datetime
from pydantic import BaseModel, Field


class ProposalCreate(BaseModel):
    requirement_id: str
    service_id: str
    proposed_price: float = Field(gt=0)
    timeline_days: int = Field(gt=0)
    payment_terms: str
    liability_clause: str
    termination_clause: str
    special_terms: str | None = None


class CounterProposalRequest(BaseModel):
    proposed_price: float = Field(gt=0)
    timeline_days: int = Field(gt=0)
    payment_terms: str
    liability_clause: str
    termination_clause: str
    special_terms: str | None = None
    notes: str | None = None


class RejectRequest(BaseModel):
    reason: str = Field(min_length=5)


class EscalateRequest(BaseModel):
    reason: str = Field(min_length=5)


class VersionBrief(BaseModel):
    version: int
    proposed_by: str
    price: float
    timeline_days: int
    payment_terms: str
    created_at: datetime


class ProposalResponse(BaseModel):
    id: str
    requirement_id: str
    service_id: str
    buyer_id: str
    seller_id: str
    status: str
    current_version: int
    max_rounds: int
    rounds_remaining: int
    rejection_reason: str | None
    escalation_reason: str | None
    versions: list[VersionBrief]
    created_at: datetime
    updated_at: datetime


class ProposalListItem(BaseModel):
    id: str
    service_title: str
    counterpart_name: str
    status: str
    current_version: int
    price: float | None
    created_at: datetime
    updated_at: datetime
