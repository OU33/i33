from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, model_validator


class InvoiceBaseIn(BaseModel):
    project_id: str
    vendor_id: str
    category_id: str | None = None
    document_id: str | None = None
    invoice_number: str = Field(min_length=1, max_length=100)
    issue_date: date
    base_amount: Decimal
    vat_amount: Decimal
    total_amount: Decimal
    currency: str = Field(default="EUR", min_length=3, max_length=3)
    notes: str | None = None

    @model_validator(mode="after")
    def validate_amounts(self) -> "InvoiceBaseIn":
        if self.base_amount < 0 or self.vat_amount < 0 or self.total_amount < 0:
            raise ValueError("Amounts must be >= 0")
        diff = abs((self.base_amount + self.vat_amount) - self.total_amount)
        if diff > Decimal("0.01"):
            raise ValueError("total_amount must be base_amount + vat_amount (tolerance 0.01)")
        if not self.invoice_number:
            raise ValueError("invoice_number is required")
        return self


class InvoiceCreateRequest(InvoiceBaseIn):
    source: str = Field(default="manual", pattern="^(manual|ocr)$")


class InvoicePatchRequest(BaseModel):
    project_id: str | None = None
    vendor_id: str | None = None
    category_id: str | None = None
    document_id: str | None = None
    invoice_number: str | None = Field(default=None, min_length=1, max_length=100)
    issue_date: date | None = None
    base_amount: Decimal | None = None
    vat_amount: Decimal | None = None
    total_amount: Decimal | None = None
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    notes: str | None = None
    status: str | None = Field(default=None, pattern="^(draft|confirmed)$")


class InvoiceOut(BaseModel):
    id: str
    company_id: str
    project_id: str
    vendor_id: str
    category_id: str | None
    document_id: str | None
    invoice_number: str
    issue_date: date
    base_amount: Decimal
    vat_amount: Decimal
    total_amount: Decimal
    currency: str
    notes: str | None
    source: str
    status: str
    created_at: datetime
    updated_at: datetime


class OCRExtractOut(BaseModel):
    proposed_fields: dict
    confidence_by_field: dict[str, float]
    extracted_text: str
    possible_duplicate_by_sha256: bool
    matched_document_ids: list[str]


class InvoiceConfirmRequest(BaseModel):
    status: str = Field(default="confirmed", pattern="^confirmed$")
