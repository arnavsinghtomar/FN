from datetime import datetime
from pydantic import BaseModel, Field


class ExtractRequest(BaseModel):
    raw_text: str = Field(min_length=20)


class ExtractResponse(BaseModel):
    extracted: dict
    confidence_scores: dict
    clarifying_questions: list[str]


class RequirementSubmit(BaseModel):
    raw_text: str
    category: str
    subcategory: str | None = None
    budget_min: float | None = None
    budget_max: float | None = None
    currency: str = "USD"
    timeline_days: int | None = None
    geographic_constraint: str | None = None
    quality_expectations: str | None = None
    compliance_requirements: list[str] = []
    scale_description: str | None = None
    priority: str = "medium"


class RequirementResponse(BaseModel):
    id: str
    buyer_id: str
    raw_text: str
    category: str | None
    subcategory: str | None
    budget_min: float | None
    budget_max: float | None
    currency: str
    timeline_days: int | None
    geographic_constraint: str | None
    quality_expectations: str | None
    compliance_requirements: list[str]
    scale_description: str | None
    priority: str
    confidence_scores: dict | None
    status: str
    created_at: datetime
    model_config = {"from_attributes": True}


class RequirementListItem(BaseModel):
    id: str
    category: str | None
    budget_max: float | None
    priority: str
    status: str
    created_at: datetime
    model_config = {"from_attributes": True}
