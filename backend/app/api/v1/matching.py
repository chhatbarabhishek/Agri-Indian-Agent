"""AI buyer matching + offer management router."""
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, DBSession
from app.agents.buyer_matching_agent import BuyerMatchingAgent
from app.models.models import BuyerOffer, Buyer, CropListing, OfferStatus, UserRole
from app.schemas.schemas import CreateOfferRequest, MessageResponse, OfferResponse, UpdateOfferStatusRequest

router = APIRouter(prefix="/matching", tags=["matching"])


@router.get("/{listing_id}")
async def get_matches(listing_id: uuid.UUID, current_user: CurrentUser, db: DBSession):
    """Get AI-ranked buyer matches for a given crop listing."""
    agent = BuyerMatchingAgent()
    result = await agent.rank_buyers(listing_id, db)
    return result


@router.post("/offers", response_model=OfferResponse, status_code=201)
async def create_offer(req: CreateOfferRequest, current_user: CurrentUser, db: DBSession):
    """Buyer submits an offer for a crop listing."""
    if current_user.role != UserRole.BUYER:
        raise HTTPException(403, "Only buyers can submit offers.")

    buyer_result = await db.execute(select(Buyer).where(Buyer.user_id == current_user.id))
    buyer = buyer_result.scalar_one_or_none()
    if not buyer:
        raise HTTPException(404, "Buyer profile not found.")

    listing_result = await db.execute(select(CropListing).where(CropListing.id == req.listing_id))
    listing = listing_result.scalar_one_or_none()
    if not listing:
        raise HTTPException(404, "Listing not found.")

    offer = BuyerOffer(
        buyer_id=buyer.id,
        listing_id=req.listing_id,
        offered_price=req.offered_price,
        quantity=req.quantity,
        deadline=req.deadline,
        message=req.message,
    )
    db.add(offer)
    await db.commit()
    await db.refresh(offer)

    return OfferResponse(
        id=offer.id,
        buyer_id=buyer.id,
        listing_id=offer.listing_id,
        offered_price=float(offer.offered_price),
        quantity=float(offer.quantity),
        deadline=offer.deadline,
        status=offer.status.value,
        message=offer.message,
        created_at=offer.created_at,
        buyer_org=buyer.org_name,
    )


@router.put("/offers/{offer_id}", response_model=MessageResponse)
async def update_offer_status(
    offer_id: uuid.UUID,
    req: UpdateOfferStatusRequest,
    current_user: CurrentUser,
    db: DBSession,
):
    """Farmer accepts or rejects an offer."""
    result = await db.execute(select(BuyerOffer).where(BuyerOffer.id == offer_id))
    offer = result.scalar_one_or_none()
    if not offer:
        raise HTTPException(404, "Offer not found.")
    offer.status = OfferStatus(req.status)
    await db.commit()
    return {"message": f"Offer status updated to {req.status}."}
