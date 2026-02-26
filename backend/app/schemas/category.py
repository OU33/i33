from datetime import datetime

from pydantic import BaseModel, Field


class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)


class CategoryPatchRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)


class CategoryOut(BaseModel):
    id: str
    company_id: str
    name: str
    created_at: datetime
