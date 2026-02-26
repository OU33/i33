from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, require_any_role
from app.core.settings import settings
from app.db.models import CompanyMember, Document, User
from app.schemas.document import DocumentOut, SignedUrlOut
from app.services.storage import StorageService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> DocumentOut:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File is empty")

    key = f"{member.company_id}/{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}-{Path(file.filename or 'file').name}"
    storage = StorageService()
    stored = storage.upload(object_key=key, content=content, content_type=file.content_type)

    row = Document(
        company_id=member.company_id,
        uploaded_by_user_id=user.id,
        file_name=file.filename or "file",
        content_type=file.content_type,
        s3_key=stored.key,
        sha256=stored.sha256,
        size_bytes=stored.size_bytes,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return DocumentOut(
        id=row.id,
        company_id=row.company_id,
        file_name=row.file_name,
        content_type=row.content_type,
        sha256=row.sha256,
        size_bytes=row.size_bytes,
        created_at=row.created_at,
    )


def _disposition(file_name: str, inline: bool) -> str:
    mode = "inline" if inline else "attachment"
    return f'{mode}; filename="{file_name}"'


@router.get("/{document_id}/preview-url", response_model=SignedUrlOut)
async def document_preview_url(
    document_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> SignedUrlOut:
    result = await db.execute(select(Document).where(Document.id == document_id, Document.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    storage = StorageService()
    url = storage.create_signed_url(row.s3_key, _disposition(row.file_name, inline=True))
    return SignedUrlOut(url=url, expires_in_seconds=settings.signed_url_expire_seconds)


@router.get("/{document_id}/download-url", response_model=SignedUrlOut)
async def document_download_url(
    document_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> SignedUrlOut:
    result = await db.execute(select(Document).where(Document.id == document_id, Document.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    storage = StorageService()
    url = storage.create_signed_url(row.s3_key, _disposition(row.file_name, inline=False))
    return SignedUrlOut(url=url, expires_in_seconds=settings.signed_url_expire_seconds)
