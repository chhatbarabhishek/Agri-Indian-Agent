"""
Crop listings router: create, browse, update, soft-delete.
"""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, DBSession
from app.models.models import Crop, CropListing, Farmer, ListingStatus, QualityGrade, UserRole
from app.schemas.schemas import CreateListingRequest, ListingResponse, MessageResponse

router = APIRouter(prefix="/listings", tags=["listings"])


async def _get_farmer(user_id: uuid.UUID, db: AsyncSession) -> Farmer:
    result = await db.execute(select(Farmer).where(Farmer.user_id == user_id))
    farmer = result.scalar_one_or_none()
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer profile not found.")
    return farmer


@router.post("", response_model=ListingResponse, status_code=201)
async def create_listing(req: CreateListingRequest, current_user: CurrentUser, db: DBSession):
    """Farmers create a new crop listing."""
    if current_user.role != UserRole.FARMER:
        raise HTTPException(status_code=403, detail="Only farmers can create listings.")
    farmer = await _get_farmer(current_user.id, db)

    crop_result = await db.execute(select(Crop).where(Crop.id == req.crop_id))
    crop = crop_result.scalar_one_or_none()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found.")

    listing = CropListing(
        farmer_id=farmer.id,
        crop_id=req.crop_id,
        quantity_qtl=req.quantity_qtl,
        quality_grade=QualityGrade(req.quality_grade),
        expected_price=req.expected_price,
        harvest_date=req.harvest_date,
        available_from=req.available_from,
        location=req.location,
        district=req.district,
        description=req.description,
    )
    db.add(listing)
    await db.commit()
    await db.refresh(listing)

    return ListingResponse(
        id=listing.id,
        farmer_id=farmer.id,
        crop_name=crop.name,
        variety=crop.variety,
        quantity_qtl=float(listing.quantity_qtl),
        quality_grade=listing.quality_grade.value,
        expected_price=float(listing.expected_price),
        status=listing.status.value,
        harvest_date=listing.harvest_date,
        available_from=listing.available_from,
        location=listing.location,
        district=listing.district,
        description=listing.description,
        created_at=listing.created_at,
    )


@router.get("", response_model=list[ListingResponse])
async def browse_listings(
    _user: CurrentUser,
    db: DBSession,
    crop: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    status: str = Query("ACTIVE"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    """Browse active crop listings with optional filters."""
    from sqlalchemy.orm import selectinload
    q = (
        select(CropListing, Crop)
        .join(Crop, CropListing.crop_id == Crop.id)
        .where(CropListing.deleted_at.is_(None))
        .where(CropListing.status == ListingStatus(status))
        .offset((page - 1) * size)
        .limit(size)
    )
    if district:
        q = q.where(CropListing.district.ilike(f"%{district}%"))
    if crop:
        q = q.where(Crop.name.ilike(f"%{crop}%"))

    result = await db.execute(q)
    rows = result.all()

    return [
        ListingResponse(
            id=listing.id,
            farmer_id=listing.farmer_id,
            crop_name=crop_obj.name,
            variety=crop_obj.variety,
            quantity_qtl=float(listing.quantity_qtl),
            quality_grade=listing.quality_grade.value,
            expected_price=float(listing.expected_price),
            status=listing.status.value,
            harvest_date=listing.harvest_date,
            available_from=listing.available_from,
            location=listing.location,
            district=listing.district,
            description=listing.description,
            created_at=listing.created_at,
        )
        for listing, crop_obj in rows
    ]


@router.delete("/{listing_id}", response_model=MessageResponse)
async def withdraw_listing(listing_id: uuid.UUID, current_user: CurrentUser, db: DBSession):
    """Soft-delete (withdraw) a listing."""
    from datetime import datetime, timezone
    result = await db.execute(select(CropListing).where(CropListing.id == listing_id))
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found.")

    farmer = await _get_farmer(current_user.id, db)
    if listing.farmer_id != farmer.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized.")

    listing.status = ListingStatus.WITHDRAWN
    listing.deleted_at = datetime.now(timezone.utc)
    await db.commit()
    return {"message": "Listing withdrawn."}
