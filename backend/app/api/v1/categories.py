from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, require_any_role
from app.db.models import Category, CompanyMember
from app.schemas.category import CategoryCreateRequest, CategoryOut, CategoryPatchRequest

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
async def list_categories(
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[CategoryOut]:
    result = await db.execute(select(Category).where(Category.company_id == member.company_id).order_by(Category.created_at.desc()))
    rows = result.scalars().all()
    return [CategoryOut(**{k: getattr(row, k) for k in CategoryOut.model_fields.keys()}) for row in rows]


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreateRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> CategoryOut:
    row = Category(company_id=member.company_id, name=payload.name)
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return CategoryOut(**{k: getattr(row, k) for k in CategoryOut.model_fields.keys()})


@router.patch("/{category_id}", response_model=CategoryOut)
async def patch_category(
    category_id: str,
    payload: CategoryPatchRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> CategoryOut:
    result = await db.execute(select(Category).where(Category.id == category_id, Category.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    row.name = payload.name
    await db.commit()
    await db.refresh(row)
    return CategoryOut(**{k: getattr(row, k) for k in CategoryOut.model_fields.keys()})


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> None:
    result = await db.execute(select(Category).where(Category.id == category_id, Category.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    await db.delete(row)
    await db.commit()
