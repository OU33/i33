from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, require_any_role
from app.db.models import CompanyMember, Vendor
from app.schemas.vendor import VendorCreateRequest, VendorOut, VendorPatchRequest

router = APIRouter(prefix="/vendors", tags=["vendors"])


@router.get("", response_model=list[VendorOut])
async def list_vendors(
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[VendorOut]:
    result = await db.execute(select(Vendor).where(Vendor.company_id == member.company_id).order_by(Vendor.created_at.desc()))
    rows = result.scalars().all()
    return [VendorOut(**{k: getattr(row, k) for k in VendorOut.model_fields.keys()}) for row in rows]


@router.post("", response_model=VendorOut, status_code=status.HTTP_201_CREATED)
async def create_vendor(
    payload: VendorCreateRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> VendorOut:
    row = Vendor(company_id=member.company_id, name=payload.name, tax_id=payload.tax_id)
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return VendorOut(**{k: getattr(row, k) for k in VendorOut.model_fields.keys()})


@router.get("/{vendor_id}", response_model=VendorOut)
async def get_vendor(
    vendor_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> VendorOut:
    result = await db.execute(select(Vendor).where(Vendor.id == vendor_id, Vendor.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found")
    return VendorOut(**{k: getattr(row, k) for k in VendorOut.model_fields.keys()})


@router.patch("/{vendor_id}", response_model=VendorOut)
async def patch_vendor(
    vendor_id: str,
    payload: VendorPatchRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> VendorOut:
    result = await db.execute(select(Vendor).where(Vendor.id == vendor_id, Vendor.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(row, key, value)
    await db.commit()
    await db.refresh(row)
    return VendorOut(**{k: getattr(row, k) for k in VendorOut.model_fields.keys()})


@router.delete("/{vendor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vendor(
    vendor_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> None:
    result = await db.execute(select(Vendor).where(Vendor.id == vendor_id, Vendor.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found")
    await db.delete(row)
    await db.commit()
