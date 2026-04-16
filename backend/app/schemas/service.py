from datetime import datetime
from pydantic import BaseModel, Field


class TierCreate(BaseModel):
    name: str
    price: float = Field(gt=0)
    description: str


class TierResponse(BaseModel):
    id: str
    name: str
    price: float
    description: str
    model_config = {"from_attributes": True}


class ServiceCreate(BaseModel):
    title: str = Field(min_length=3)
    category: str
    subcategory: str
    description: str = Field(min_length=100)
    base_price: float = Field(gt=0)
    pricing_model: str = Field(pattern=r"^(fixed|hourly|monthly)$")
    tiers: list[TierCreate] = Field(min_length=1, max_length=3)
    timeline_min_days: int = Field(gt=0)
    timeline_max_days: int = Field(gt=0)
    regions: list[str] = []
    certifications: list[str] = []
    default_liability: str | None = None
    default_termination: str | None = None


class ServiceUpdate(BaseModel):
    title: str | None = None
    category: str | None = None
    subcategory: str | None = None
    description: str | None = None
    base_price: float | None = Field(None, gt=0)
    pricing_model: str | None = None
    timeline_min_days: int | None = Field(None, gt=0)
    timeline_max_days: int | None = Field(None, gt=0)
    regions: list[str] | None = None
    certifications: list[str] | None = None
    default_liability: str | None = None
    default_termination: str | None = None


class SellerBrief(BaseModel):
    id: str
    company_name: str
    name: str
    model_config = {"from_attributes": True}


class ServiceResponse(BaseModel):
    id: str
    seller_id: str
    title: str
    category: str
    subcategory: str
    description: str
    base_price: float
    pricing_model: str
    timeline_min_days: int
    timeline_max_days: int
    regions: list[str]
    certifications: list[str]
    is_active: bool
    tiers: list[TierResponse]
    created_at: datetime
    model_config = {"from_attributes": True}


class ServiceListItem(BaseModel):
    id: str
    title: str
    category: str
    subcategory: str
    base_price: float
    pricing_model: str
    regions: list[str]
    certifications: list[str]
    is_active: bool
    seller: SellerBrief | None = None
    created_at: datetime
    model_config = {"from_attributes": True}


class PaginatedServices(BaseModel):
    items: list[ServiceListItem]
    total: int
    page: int
    pages: int
