from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class InvitationCreateRequest(BaseModel):
    invited_email: EmailStr
    role: str = Field(pattern="^(admin|accountant|viewer)$")


class InvitationOut(BaseModel):
    id: str
    company_id: str
    invited_email: EmailStr
    role: str
    token: str
    accepted: bool
    created_at: datetime
    accepted_at: datetime | None


class InvitationAcceptRequest(BaseModel):
    token: str = Field(min_length=16, max_length=128)
