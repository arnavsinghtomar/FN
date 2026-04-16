from pydantic import BaseModel


class ClauseScore(BaseModel):
    score: int
    explanation: str


class RedFlag(BaseModel):
    clause: str
    issue: str
    suggestion: str


class NegotiationAnalysis(BaseModel):
    risk_score: int
    risk_level: str
    clause_scores: dict[str, ClauseScore]
    red_flags: list[RedFlag]
    margin_score: float
    margin_assessment: str
    recommendation: str
    suggested_actions: list[str]
    justification: str
