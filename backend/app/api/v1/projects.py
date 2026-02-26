from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, require_any_role
from app.db.models import CompanyMember, Project
from app.schemas.project import ProjectCreateRequest, ProjectOut, ProjectPatchRequest

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
async def list_projects(
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[ProjectOut]:
    result = await db.execute(select(Project).where(Project.company_id == member.company_id).order_by(Project.created_at.desc()))
    rows = result.scalars().all()
    return [ProjectOut(**{k: getattr(row, k) for k in ProjectOut.model_fields.keys()}) for row in rows]


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreateRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> ProjectOut:
    row = Project(company_id=member.company_id, name=payload.name, code=payload.code)
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return ProjectOut(**{k: getattr(row, k) for k in ProjectOut.model_fields.keys()})


@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(
    project_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> ProjectOut:
    result = await db.execute(select(Project).where(Project.id == project_id, Project.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return ProjectOut(**{k: getattr(row, k) for k in ProjectOut.model_fields.keys()})


@router.patch("/{project_id}", response_model=ProjectOut)
async def patch_project(
    project_id: str,
    payload: ProjectPatchRequest,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> ProjectOut:
    result = await db.execute(select(Project).where(Project.id == project_id, Project.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(row, key, value)
    await db.commit()
    await db.refresh(row)
    return ProjectOut(**{k: getattr(row, k) for k in ProjectOut.model_fields.keys()})


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> None:
    result = await db.execute(select(Project).where(Project.id == project_id, Project.company_id == member.company_id))
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    await db.delete(row)
    await db.commit()
