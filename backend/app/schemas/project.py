from datetime import datetime

from pydantic import BaseModel, Field


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    code: str | None = Field(default=None, max_length=50)


class ProjectPatchRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    code: str | None = Field(default=None, max_length=50)
    is_active: bool | None = None


class ProjectOut(BaseModel):
    id: str
    company_id: str
    name: str
    code: str | None
    is_active: bool
    created_at: datetime
