from datetime import datetime
from pydantic import BaseModel


class ContractResponse(BaseModel):
    id: str
    proposal_id: str
    status: str
    version: str
    document_url: str | None
    document_hash: str | None
    signatures: list["SignatureInfo"]
    created_at: datetime


class SignatureInfo(BaseModel):
    user_id: str
    method: str
    signed_at: datetime


class SignRequest(BaseModel):
    signature_data: str  # base64 encoded signature image
    method: str = "in_app"  # in_app or docusign


class SignResponse(BaseModel):
    signed: bool
    both_signed: bool
    message: str
