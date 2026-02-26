from datetime import datetime

from pydantic import BaseModel, Field


class VendorCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    tax_id: str | None = Field(default=None, max_length=50)


class VendorPatchRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    tax_id: str | None = Field(default=None, max_length=50)


class VendorOut(BaseModel):
    id: str
    company_id: str
    name: str
    tax_id: str | None
    created_at: datetime
