from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_refresh_token
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.core.settings import settings
from app.db.models import CompanyMember, User
from app.db.models.enums import AuditActionEnum
from app.schemas.auth import AuthTokensOut, LoginRequest, MeOut, RegisterRequest, UserOut
from app.schemas.company import MembershipOut
from app.services.audit import write_audit_log

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db_session)) -> UserOut:
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(email=payload.email, full_name=payload.full_name, hashed_password=hash_password(payload.password))
    db.add(user)
    await write_audit_log(db, action=AuditActionEnum.register.value, user_id=None, details=f"email={payload.email}")
    await db.commit()
    await db.refresh(user)
    return UserOut(id=user.id, email=user.email, full_name=user.full_name)


@router.post("/login", response_model=AuthTokensOut)
async def login(payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db_session)) -> AuthTokensOut:
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=refresh_token,
        httponly=True,
        secure=settings.refresh_cookie_secure,
        samesite=settings.refresh_cookie_samesite,
        max_age=settings.refresh_token_days * 24 * 60 * 60,
        path="/",
    )

    await write_audit_log(db, action=AuditActionEnum.login.value, user_id=user.id)
    await db.commit()
    return AuthTokensOut(access_token=access_token)


@router.post("/refresh", response_model=AuthTokensOut)
async def refresh(
    response: Response,
    refresh_token: str = Depends(get_refresh_token),
    db: AsyncSession = Depends(get_db_session),
) -> AuthTokensOut:
    try:
        payload = decode_refresh_token(refresh_token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    new_access = create_access_token(user.id)
    new_refresh = create_refresh_token(user.id)
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=new_refresh,
        httponly=True,
        secure=settings.refresh_cookie_secure,
        samesite=settings.refresh_cookie_samesite,
        max_age=settings.refresh_token_days * 24 * 60 * 60,
        path="/",
    )

    await write_audit_log(db, action=AuditActionEnum.refresh.value, user_id=user.id)
    await db.commit()
    return AuthTokensOut(access_token=new_access)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> Response:
    response.delete_cookie(settings.refresh_cookie_name, path="/")
    await write_audit_log(db, action=AuditActionEnum.logout.value, user_id=user.id)
    await db.commit()
    return response


@router.get("/me", response_model=MeOut)
async def me(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)) -> MeOut:
    result = await db.execute(select(CompanyMember).where(CompanyMember.user_id == user.id))
    memberships = result.scalars().all()
    mapped = [
        MembershipOut(id=m.id, company_id=m.company_id, user_id=m.user_id, role=m.role)
        for m in memberships
    ]
    return MeOut(user=UserOut(id=user.id, email=user.email, full_name=user.full_name), memberships=mapped)
