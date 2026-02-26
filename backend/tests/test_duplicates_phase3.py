from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Company, Document, Invoice, Project, Vendor
from app.services.duplicates import find_duplicate_documents_by_sha256, find_duplicate_invoices_by_fields


@pytest.mark.asyncio
async def test_duplicate_by_sha256(db_session: AsyncSession):
    company = Company(id="c1", name="Comp Dupes")
    db_session.add(company)
    await db_session.flush()

    doc1 = Document(
        company_id="c1",
        uploaded_by_user_id=None,
        file_name="a.pdf",
        content_type="application/pdf",
        s3_key="c1/a.pdf",
        sha256="abc123",
        size_bytes=100,
    )
    doc2 = Document(
        company_id="c1",
        uploaded_by_user_id=None,
        file_name="b.pdf",
        content_type="application/pdf",
        s3_key="c1/b.pdf",
        sha256="abc123",
        size_bytes=101,
    )
    db_session.add_all([doc1, doc2])
    await db_session.commit()

    matches = await find_duplicate_documents_by_sha256(db_session, company_id="c1", sha256="abc123")
    assert len(matches) == 2


@pytest.mark.asyncio
async def test_duplicate_by_invoice_fields(db_session: AsyncSession):
    company = Company(id="c2", name="Comp Invoice Dupes")
    project = Project(id="p1", company_id="c2", name="P1", code="P1", is_active=True)
    vendor = Vendor(id="v1", company_id="c2", name="Vendor", tax_id="V1")
    db_session.add_all([company, project, vendor])
    await db_session.flush()

    inv1 = Invoice(
        company_id="c2",
        project_id="p1",
        vendor_id="v1",
        category_id=None,
        document_id=None,
        invoice_number="INV-1",
        issue_date=date(2024, 1, 1),
        base_amount=Decimal("100.00"),
        vat_amount=Decimal("21.00"),
        total_amount=Decimal("121.00"),
        currency="EUR",
        source="manual",
        status="draft",
    )
    db_session.add(inv1)
    await db_session.commit()

    matches = await find_duplicate_invoices_by_fields(
        db_session,
        company_id="c2",
        vendor_id="v1",
        invoice_number="INV-1",
        issue_date=date(2024, 1, 1),
        base_amount=Decimal("100.00"),
    )
    assert len(matches) == 1
