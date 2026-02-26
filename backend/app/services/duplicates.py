from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Document, Invoice


async def find_duplicate_documents_by_sha256(db: AsyncSession, company_id: str, sha256: str) -> list[Document]:
    result = await db.execute(
        select(Document).where(
            Document.company_id == company_id,
            Document.sha256 == sha256,
        )
    )
    return list(result.scalars().all())


async def find_duplicate_invoices_by_fields(
    db: AsyncSession,
    company_id: str,
    vendor_id: str,
    invoice_number: str,
    issue_date: date,
    base_amount: Decimal,
    exclude_invoice_id: str | None = None,
) -> list[Invoice]:
    stmt = select(Invoice).where(
        Invoice.company_id == company_id,
        Invoice.vendor_id == vendor_id,
        Invoice.invoice_number == invoice_number,
        Invoice.issue_date == issue_date,
        Invoice.base_amount == base_amount,
    )
    if exclude_invoice_id:
        stmt = stmt.where(Invoice.id != exclude_invoice_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())
