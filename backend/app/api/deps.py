from collections.abc import Callable

from fastapi import Cookie, Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.core.settings import settings
from app.db.models import CompanyMember, User
from app.db.session import get_db_session

bearer_scheme = HTTPBearer(auto_error=True)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db_session),
) -> User:
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token") from exc

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


async def get_refresh_token(refresh_cookie: str | None = Cookie(default=None, alias=settings.refresh_cookie_name)) -> str:
    if not refresh_cookie:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token")
    return refresh_cookie


async def get_active_company_member(
    x_company_id: str | None = Header(default=None, alias="X-Company-Id"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> CompanyMember:
    if not x_company_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Company-Id header is required")

    result = await db.execute(
        select(CompanyMember).where(
            CompanyMember.company_id == x_company_id,
            CompanyMember.user_id == user.id,
        )
    )
    membership = result.scalar_one_or_none()
    if membership is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No membership for selected company")
    return membership


def require_role(role: str) -> Callable:
    async def _dep(member: CompanyMember = Depends(get_active_company_member)) -> CompanyMember:
        if member.role != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return member

    return _dep


def require_any_role(roles: set[str]) -> Callable:
    async def _dep(member: CompanyMember = Depends(get_active_company_member)) -> CompanyMember:
        if member.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return member

    return _dep
