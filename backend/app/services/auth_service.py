"""
Authentication service: register, login, refresh.
"""
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Buyer, Farmer, User, UserRole
from app.schemas.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.utils.security import create_access_token, create_refresh_token, decode_token, hash_password, verify_password


async def register_user(req: RegisterRequest, db: AsyncSession) -> TokenResponse:
    # Check duplicate email
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered.")

    # Create base user
    user = User(
        email=req.email,
        password_hash=hash_password(req.password),
        role=UserRole(req.role),
        is_active=True,
        lang_pref=req.lang_pref,
    )
    if req.phone:
        user.phone = req.phone
    db.add(user)
    await db.flush()  # get user.id

    # Create role-specific profile
    if req.role == "FARMER":
        profile = Farmer(
            user_id=user.id,
            full_name=req.full_name,
            district=req.district,
        )
        db.add(profile)
    elif req.role == "BUYER":
        profile = Buyer(
            user_id=user.id,
            org_name=req.full_name,
            district=req.district,
        )
        db.add(profile)

    await db.commit()
    await db.refresh(user)

    return TokenResponse(
        access_token=create_access_token(str(user.id), {"role": user.role}),
        refresh_token=create_refresh_token(str(user.id)),
        role=user.role,
        user_id=str(user.id),
    )


async def login_user(req: LoginRequest, db: AsyncSession) -> TokenResponse:
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )
    if not user.is_active or user.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive.")

    user.last_login = datetime.now(timezone.utc)
    await db.commit()

    return TokenResponse(
        access_token=create_access_token(str(user.id), {"role": user.role}),
        refresh_token=create_refresh_token(str(user.id)),
        role=user.role,
        user_id=str(user.id),
    )


async def refresh_access(refresh_token: str, db: AsyncSession) -> TokenResponse:
    from jose import JWTError
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise ValueError
        user_id = payload["sub"]
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")

    return TokenResponse(
        access_token=create_access_token(str(user.id), {"role": user.role}),
        refresh_token=create_refresh_token(str(user.id)),
        role=user.role,
        user_id=str(user.id),
    )
