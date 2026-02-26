from datetime import datetime

from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: str
    company_id: str
    file_name: str
    content_type: str | None
    sha256: str
    size_bytes: int
    created_at: datetime


class SignedUrlOut(BaseModel):
    url: str
    expires_in_seconds: int
