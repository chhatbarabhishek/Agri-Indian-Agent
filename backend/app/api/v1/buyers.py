"""Buyers API router."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, DBSession, RequireBuyer
from app.models.models import Buyer, UserRole
from app.schemas.schemas import BuyerProfileResponse

router = APIRouter(prefix="/buyers", tags=["buyers"])


@router.get("", response_model=list[BuyerProfileResponse])
async def list_buyers(
    _user: CurrentUser,
    db: DBSession,
    district: str | None = Query(None),
    verified_only: bool = Query(False),
):
    """List all registered buyers with optional filters."""
    q = select(Buyer)
    if district:
        q = q.where(Buyer.district.ilike(f"%{district}%"))
    if verified_only:
        q = q.where(Buyer.is_verified == True)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/me", response_model=BuyerProfileResponse)
async def get_my_buyer_profile(current_user: CurrentUser, db: DBSession):
    """Return the authenticated buyer's profile."""
    if current_user.role != UserRole.BUYER:
        raise HTTPException(status_code=403, detail="Only buyers can access this endpoint.")
    result = await db.execute(select(Buyer).where(Buyer.user_id == current_user.id))
    buyer = result.scalar_one_or_none()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer profile not found.")
    return buyer


@router.get("/{buyer_id}", response_model=BuyerProfileResponse)
async def get_buyer(buyer_id: uuid.UUID, _user: CurrentUser, db: DBSession):
    """Get a specific buyer by ID."""
    result = await db.execute(select(Buyer).where(Buyer.id == buyer_id))
    buyer = result.scalar_one_or_none()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found.")
    return buyer
