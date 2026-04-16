from pydantic import BaseModel
from app.schemas.service import SellerBrief


class MatchScores(BaseModel):
    composite: float
    price_fit: float
    category_match: float
    region_match: float
    certification_match: float


class MatchResult(BaseModel):
    rank: int
    service_id: str
    title: str
    category: str
    base_price: float
    pricing_model: str
    regions: list[str]
    certifications: list[str]
    seller: SellerBrief | None
    scores: MatchScores
    match_percentage: int


class MatchResponse(BaseModel):
    requirement_id: str
    total_matches: int
    matches: list[MatchResult]
