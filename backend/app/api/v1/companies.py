import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, require_any_role
from app.db.models import Category, Company, CompanyInvitation, CompanyMember, User
from app.db.models.enums import AuditActionEnum, RoleEnum
from app.schemas.company import CompanyCreateRequest, CompanyMemberOut, CompanyOut
from app.schemas.invitation import InvitationCreateRequest, InvitationOut
from app.services.audit import write_audit_log

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("", response_model=list[CompanyOut])
async def list_companies(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)) -> list[CompanyOut]:
    result = await db.execute(
        select(Company)
        .join(CompanyMember, CompanyMember.company_id == Company.id)
        .where(CompanyMember.user_id == user.id)
        .order_by(Company.created_at.desc())
    )
    companies = result.scalars().all()
    return [CompanyOut(id=c.id, name=c.name, created_at=c.created_at) for c in companies]


@router.post("", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
async def create_company(
    payload: CompanyCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> CompanyOut:
    company = Company(name=payload.name)
    db.add(company)
    await db.flush()

    owner_member = CompanyMember(company_id=company.id, user_id=user.id, role=RoleEnum.admin.value)
    db.add(owner_member)
    db.add(Category(company_id=company.id, name="Mano de obra"))
    await db.commit()
    await db.refresh(company)
    return CompanyOut(id=company.id, name=company.name, created_at=company.created_at)


@router.get("/{company_id}", response_model=CompanyOut)
async def get_company(
    company_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> CompanyOut:
    result = await db.execute(
        select(Company)
        .join(CompanyMember, CompanyMember.company_id == Company.id)
        .where(Company.id == company_id, CompanyMember.user_id == user.id)
    )
    company = result.scalar_one_or_none()
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return CompanyOut(id=company.id, name=company.name, created_at=company.created_at)


@router.get("/{company_id}/members", response_model=list[CompanyMemberOut])
async def list_members(
    company_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[CompanyMemberOut]:
    if member.company_id != company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Company header mismatch")

    result = await db.execute(
        select(CompanyMember, User)
        .join(User, User.id == CompanyMember.user_id)
        .where(CompanyMember.company_id == company_id)
    )
    rows = result.all()
    return [
        CompanyMemberOut(
            id=member_row.id,
            company_id=member_row.company_id,
            user_id=member_row.user_id,
            email=member_user.email,
            full_name=member_user.full_name,
            role=member_row.role,
        )
        for member_row, member_user in rows
    ]


@router.post("/{company_id}/invitations", response_model=InvitationOut, status_code=status.HTTP_201_CREATED)
async def create_invitation(
    company_id: str,
    payload: InvitationCreateRequest,
    user: User = Depends(get_current_user),
    member: CompanyMember = Depends(require_any_role({"admin", "accountant"})),
    db: AsyncSession = Depends(get_db_session),
) -> InvitationOut:
    if member.company_id != company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Company header mismatch")

    invitation = CompanyInvitation(
        company_id=company_id,
        invited_email=payload.invited_email,
        role=payload.role,
        token=secrets.token_urlsafe(32),
        created_by_user_id=user.id,
    )
    db.add(invitation)
    await db.flush()
    await write_audit_log(
        db,
        action=AuditActionEnum.invitation_created.value,
        user_id=user.id,
        company_id=company_id,
        target_type="company_invitation",
        target_id=invitation.id,
        details=f"email={payload.invited_email},role={payload.role}",
    )
    await db.commit()
    await db.refresh(invitation)
    return InvitationOut(
        id=invitation.id,
        company_id=invitation.company_id,
        invited_email=invitation.invited_email,
        role=invitation.role,
        token=invitation.token,
        accepted=invitation.accepted,
        created_at=invitation.created_at,
        accepted_at=invitation.accepted_at,
    )


@router.get("/{company_id}/invitations", response_model=list[InvitationOut])
async def list_invitations(
    company_id: str,
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
) -> list[InvitationOut]:
    if member.company_id != company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Company header mismatch")

    result = await db.execute(
        select(CompanyInvitation)
        .where(CompanyInvitation.company_id == company_id)
        .order_by(CompanyInvitation.created_at.desc())
    )
    invitations = result.scalars().all()
    return [
        InvitationOut(
            id=i.id,
            company_id=i.company_id,
            invited_email=i.invited_email,
            role=i.role,
            token=i.token,
            accepted=i.accepted,
            created_at=i.created_at,
            accepted_at=i.accepted_at,
        )
        for i in invitations
    ]
