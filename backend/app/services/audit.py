from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AuditLog


async def write_audit_log(
    db: AsyncSession,
    action: str,
    user_id: str | None = None,
    company_id: str | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    details: str | None = None,
) -> None:
    db.add(
        AuditLog(
            action=action,
            user_id=user_id,
            company_id=company_id,
            target_type=target_type,
            target_id=target_id,
            details=details,
        )
    )
