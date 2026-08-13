"""Farmers API router."""
import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import CurrentUser, DBSession, RequireFarmer, RequireAdmin
from app.models.models import Farmer, UserRole
from app.schemas.schemas import FarmerProfileResponse
from sqlalchemy import select

router = APIRouter(prefix="/farmers", tags=["farmers"])


@router.get("/me", response_model=FarmerProfileResponse)
async def get_my_profile(current_user: CurrentUser, db: DBSession):
    """Return the authenticated farmer's profile."""
    if current_user.role != UserRole.FARMER:
        raise HTTPException(status_code=403, detail="Only farmers can access this endpoint.")
    result = await db.execute(select(Farmer).where(Farmer.user_id == current_user.id))
    farmer = result.scalar_one_or_none()
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer profile not found.")
    return farmer


@router.get("/me/dashboard")
async def farmer_dashboard(current_user: CurrentUser, db: DBSession):
    """Quick dashboard snapshot for the authenticated farmer."""
    from app.services.market_data.factory import get_market_data_provider
    from app.config.settings import get_settings
    settings = get_settings()

    provider = get_market_data_provider()
    cotton_prices = await provider.get_current_prices(crop_name="Cotton")
    groundnut_prices = await provider.get_current_prices(crop_name="Groundnut")

    # Best price per crop
    def best_modal(prices: list[dict]) -> float:
        return max((p["modal_price"] for p in prices), default=0.0)

    return {
        "farmer_id": str(current_user.id),
        "demo_mode": settings.DEMO_MODE,
        "market_snapshot": {
            "cotton": {
                "modal_price": best_modal(cotton_prices),
                "currency": "INR",
                "unit": "quintal",
                "is_demo": provider.is_demo,
            },
            "groundnut": {
                "modal_price": best_modal(groundnut_prices),
                "currency": "INR",
                "unit": "quintal",
                "is_demo": provider.is_demo,
            },
        },
        "demo_notice": "Market data shown is simulated for demonstration purposes." if provider.is_demo else None,
    }
