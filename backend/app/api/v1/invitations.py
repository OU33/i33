from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session
from app.db.models import CompanyInvitation, CompanyMember, User
from app.db.models.enums import AuditActionEnum
from app.schemas.company import MembershipOut
from app.schemas.invitation import InvitationAcceptRequest
from app.services.audit import write_audit_log

router = APIRouter(prefix="/invitations", tags=["invitations"])


@router.post("/accept", response_model=MembershipOut, status_code=status.HTTP_201_CREATED)
async def accept_invitation(
    payload: InvitationAcceptRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> MembershipOut:
    result = await db.execute(select(CompanyInvitation).where(CompanyInvitation.token == payload.token))
    invitation = result.scalar_one_or_none()
    if invitation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
    if invitation.accepted:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invitation already accepted")
    if invitation.invited_email.lower() != user.email.lower():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invitation email does not match user")

    existing = await db.execute(
        select(CompanyMember).where(
            CompanyMember.company_id == invitation.company_id,
            CompanyMember.user_id == user.id,
        )
    )
    member = existing.scalar_one_or_none()
    if member is None:
        member = CompanyMember(company_id=invitation.company_id, user_id=user.id, role=invitation.role)
        db.add(member)
        await db.flush()

    invitation.accepted = True
    invitation.accepted_by_user_id = user.id
    invitation.accepted_at = datetime.now(UTC)

    await write_audit_log(
        db,
        action=AuditActionEnum.invitation_accepted.value,
        user_id=user.id,
        company_id=invitation.company_id,
        target_type="company_invitation",
        target_id=invitation.id,
    )
    await db.commit()
    await db.refresh(member)

    return MembershipOut(id=member.id, company_id=member.company_id, user_id=member.user_id, role=member.role)
