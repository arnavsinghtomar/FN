from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserProfile(BaseModel):
    id: str
    email: str
    name: str
    company_name: str
    industry: str
    role: str
    bio: str | None = None
    avatar_url: str | None = None
    is_verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UpdateProfileRequest(BaseModel):
    name: str | None = Field(None, min_length=2)
    company_name: str | None = Field(None, min_length=2)
    industry: str | None = None
    bio: str | None = None
    avatar_url: str | None = None
