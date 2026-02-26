import hashlib
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, require_any_role
from app.db.models import Category, CompanyMember, Document, Invoice, Project, User, Vendor
from app.schemas.invoice import (
    InvoiceConfirmRequest,
    InvoiceCreateRequest,
    InvoiceOut,
    InvoicePatchRequest,
    OCRExtractOut,
)
from app.services.audit import write_audit_log
from app.services.duplicates import find_duplicate_documents_by_sha256, find_duplicate_invoices_by_fields
from app.services.ocr.interfaces import OCRInput
from app.services.ocr.orchestrator import OCROrchestrator

router = APIRouter(prefix="/invoices", tags=["invoices"])


def _to_out(row: Invoice) -> InvoiceOut:
    return InvoiceOut(
        id=row.id,
        company_id=row.company_id,
        project_id=row.project_id,
        vendor_id=row.vendor_id,
        category_id=row.category_id,
        document_id=row.document_id,
        invoice_number=row.invoice_number,
        issue_date=row.issue_date,
        base_amount=row.base_amount,
        vat_amount=row.vat_amount,
        total_amount=row.total_amount,
        currency=row.currency,
        notes=row.notes,
        source=row.source,
        status=row.status,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


async def _ensure_fk_company_scope(
    db: AsyncSession,
    company_id: str,
    project_id: str,
    vendor_id: str,
    category_id: str | None,
    document_id: str | None,
) -> None:
    project = await db.execute(select(Project.id).where(Project.id == project_id, Project.company_id == company_id))
    if project.scalar_one_or_none() is None:
        raise HTTPException(status_code=400, detail="project_id not found in active company")

    vendor = await db.execute(select(Vendor.id).where(Vendor.id == vendor_id, Vendor.company_id == company_id))
    if vendor.scalar_one_or_none() is None:
        raise HTTPException(status_code=400, detail="vendor_id not found in active company")

    if category_id:
        category = await db.execute(select(Category.id).where(Category.id == category_id, Category.company_id == company_id))
        if category.scalar_one_or_none() is None:
            raise HTTPException(status_code=400, detail="category_id not found in active company")

    if document_id:
        doc = await db.execute(select(Document.id).where(Document.id == document_id, Document.company_id == company_id))
        if doc.scalar_one_or_none() is None:
            raise HTTPException(status_code=400, detail="document_id not found in active company")


@router.get("", response_model=list[InvoiceOut])
async def list_invoices(
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[InvoiceOut]:
    result = await db.execute(select(Invoice).where(Invoice.company_id == member.company_id).order_by(Invoice.created_at.desc()))
    return [_to_out(row) for row in result.scalars().all()]


@router.get("/search", response_model=list[InvoiceOut])
async def search_invoices(
    project_id: str | None = Query(default=None),
    vendor_id: str | None = Query(default=None),
    category_id: str | None = Query(default=None),
    issue_date_from: date | None = Query(default=None),
    issue_date_to: date | None = Query(default=None),
    min_total: Decimal | None = Query(default=None),
    max_total: Decimal | None = Query(default=None),
    invoice_number: str | None = Query(default=None),
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[InvoiceOut]:
    conditions = [Invoice.company_id == member.company_id]
    if project_id:
        conditions.append(Invoice.project_id == project_id)
    if vendor_id:
        conditions.append(Invoice.vendor_id == vendor_id)
    if category_id:
        conditions.append(Invoice.category_id == category_id)
    if issue_date_from:
        conditions.append(Invoice.issue_date >= issue_date_from)
    if issue_date_to:
        conditions.append(Invoice.issue_date <= issue_date_to)
    if min_total is not None:
        conditions.append(Invoice.total_amount >= min_total)
    if max_total is not None:
        conditions.append(Invoice.total_amount <= max_total)
    if invoice_number:
        conditions.append(Invoice.invoice_number.ilike(f"%{invoice_number}%"))

    result = await db.execute(select(Invoice).where(and_(*conditions)).order_by(Invoice.issue_date.desc()))
    return [_to_out(row) for row in result.scalars().all()]


@router.post("", response_model=InvoiceOut, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    payload: InvoiceCreateRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> InvoiceOut:
    await _ensure_fk_company_scope(
        db=db,
        company_id=member.company_id,
        project_id=payload.project_id,
        vendor_id=payload.vendor_id,
        category_id=payload.category_id,
        document_id=payload.document_id,
    )

    duplicates = await find_duplicate_invoices_by_fields(
        db=db,
        company_id=member.company_id,
        vendor_id=payload.vendor_id,
        invoice_number=payload.invoice_number,
        issue_date=payload.issue_date,
        base_amount=payload.base_amount,
    )
    if duplicates:
        raise HTTPException(status_code=409, detail="Possible duplicate invoice by fields")

    row = Invoice(company_id=member.company_id, created_by_user_id=user.id, updated_by_user_id=user.id, **payload.model_dump())
    db.add(row)
    await write_audit_log(
        db,
        action="invoice_created",
        user_id=user.id,
        company_id=member.company_id,
        target_type="invoice",
    )
    await db.commit()
    await db.refresh(row)
    return _to_out(row)


@router.get("/{invoice_id}", response_model=InvoiceOut)
async def get_invoice(
    invoice_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> InvoiceOut:
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id, Invoice.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return _to_out(row)


@router.patch("/{invoice_id}", response_model=InvoiceOut)
async def patch_invoice(
    invoice_id: str,
    payload: InvoicePatchRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> InvoiceOut:
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id, Invoice.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Invoice not found")

    updates = payload.model_dump(exclude_unset=True)
    candidate_project_id = updates.get("project_id", row.project_id)
    candidate_vendor_id = updates.get("vendor_id", row.vendor_id)
    candidate_category_id = updates.get("category_id", row.category_id)
    candidate_document_id = updates.get("document_id", row.document_id)
    await _ensure_fk_company_scope(
        db=db,
        company_id=member.company_id,
        project_id=candidate_project_id,
        vendor_id=candidate_vendor_id,
        category_id=candidate_category_id,
        document_id=candidate_document_id,
    )

    for key, value in updates.items():
        setattr(row, key, value)

    base = Decimal(str(row.base_amount))
    vat = Decimal(str(row.vat_amount))
    total = Decimal(str(row.total_amount))
    if base < 0 or vat < 0 or total < 0:
        raise HTTPException(status_code=400, detail="Amounts must be >= 0")
    if abs((base + vat) - total) > Decimal("0.01"):
        raise HTTPException(status_code=400, detail="total_amount must be base+vat")

    row.updated_by_user_id = user.id
    await write_audit_log(
        db,
        action="invoice_updated",
        user_id=user.id,
        company_id=member.company_id,
        target_type="invoice",
        target_id=row.id,
    )
    await db.commit()
    await db.refresh(row)
    return _to_out(row)


@router.delete("/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_invoice(
    invoice_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> None:
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id, Invoice.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    await db.delete(row)
    await write_audit_log(
        db,
        action="invoice_deleted",
        user_id=user.id,
        company_id=member.company_id,
        target_type="invoice",
        target_id=invoice_id,
    )
    await db.commit()


@router.post("/ocr-extract", response_model=OCRExtractOut)
async def ocr_extract(
    file: UploadFile = File(...),
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> OCRExtractOut:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="File is empty")

    payload = OCRInput(file_name=file.filename or "file", content_type=file.content_type, content=content)
    orchestrator = OCROrchestrator()
    try:
        extraction, proposed, confidence = orchestrator.extract_and_parse(payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    sha = hashlib.sha256(content).hexdigest()
    matched_documents = await find_duplicate_documents_by_sha256(db, member.company_id, sha)

    return OCRExtractOut(
        proposed_fields=proposed,
        confidence_by_field=confidence,
        extracted_text=extraction.extracted_text,
        possible_duplicate_by_sha256=len(matched_documents) > 0,
        matched_document_ids=[d.id for d in matched_documents],
    )


@router.post("/{invoice_id}/confirm", response_model=InvoiceOut)
async def confirm_invoice(
    invoice_id: str,
    _: InvoiceConfirmRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> InvoiceOut:
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id, Invoice.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    row.status = "confirmed"
    row.updated_by_user_id = user.id
    await write_audit_log(db, action="invoice_confirmed", user_id=user.id, company_id=member.company_id, target_type="invoice", target_id=row.id)
    await db.commit()
    await db.refresh(row)
    return _to_out(row)


@router.get("/{invoice_id}/possible-duplicates", response_model=list[InvoiceOut])
async def possible_duplicates(
    invoice_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[InvoiceOut]:
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id, Invoice.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Invoice not found")

    dupes = await find_duplicate_invoices_by_fields(
        db=db,
        company_id=member.company_id,
        vendor_id=row.vendor_id,
        invoice_number=row.invoice_number,
        issue_date=row.issue_date,
        base_amount=row.base_amount,
        exclude_invoice_id=row.id,
    )
    return [_to_out(item) for item in dupes]
