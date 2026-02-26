from datetime import datetime

from pydantic import BaseModel, Field


class CompanyCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)


class CompanyOut(BaseModel):
    id: str
    name: str
    created_at: datetime


class MembershipOut(BaseModel):
    id: str
    company_id: str
    user_id: str
    role: str


class CompanyMemberOut(BaseModel):
    id: str
    company_id: str
    user_id: str
    email: str
    full_name: str
    role: str
