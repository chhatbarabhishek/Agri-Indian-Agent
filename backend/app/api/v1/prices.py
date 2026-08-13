"""
Prices API router: current prices, historical, forecast, mandi comparison.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.api.deps import CurrentUser
from app.config.settings import get_settings
from app.schemas.schemas import MandiComparisonResponse, MarketPriceResponse, PriceForecastResponse
from app.services.forecasting.exp_smoothing import forecast_price
from app.services.market_data.factory import get_market_data_provider

router = APIRouter(prefix="/prices", tags=["prices"])
settings = get_settings()


@router.get("/current", response_model=list[MarketPriceResponse])
async def get_current_prices(
    _user: CurrentUser,
    crop: Optional[str] = Query(None, description="Filter by crop name: Cotton, Groundnut"),
    mandi_id: Optional[int] = Query(None),
    district: Optional[str] = Query(None),
):
    """Return today's market prices. Demo data is clearly labelled."""
    provider = get_market_data_provider()
    raw = await provider.get_current_prices(crop_name=crop, mandi_id=mandi_id, district=district)
    return [_map_price(r) for r in raw]


@router.get("/history")
async def get_price_history(
    _user: CurrentUser,
    crop: str = Query(..., description="Crop name: Cotton | Groundnut"),
    mandi_id: int = Query(...),
    days: int = Query(90, ge=7, le=365),
):
    """Return historical daily prices for charting."""
    provider = get_market_data_provider()
    history = await provider.get_historical_prices(crop_name=crop, mandi_id=mandi_id, days=days)
    return {
        "crop": crop,
        "mandi_id": mandi_id,
        "days": days,
        "data": history,
        "is_demo": provider.is_demo,
    }


@router.get("/forecast", response_model=PriceForecastResponse)
async def get_price_forecast(
    _user: CurrentUser,
    crop: str = Query(...),
    mandi_id: int = Query(...),
    horizon_days: int = Query(14, ge=3, le=60),
):
    """AI price forecast using baseline exponential smoothing model."""
    provider = get_market_data_provider()
    history = await provider.get_historical_prices(crop_name=crop, mandi_id=mandi_id, days=90)
    historical_prices = [h["modal_price"] for h in history]

    result = forecast_price(historical_prices, horizon_days=horizon_days)

    # Get mandi name from demo data
    from app.services.market_data.demo import GUJARAT_MANDIS
    mandi_name = next((m["name"] for m in GUJARAT_MANDIS if m["id"] == mandi_id), f"Mandi #{mandi_id}")

    return PriceForecastResponse(
        crop_name=crop,
        mandi_name=mandi_name,
        forecast_price_low=result["forecast_price_low"],
        forecast_price_high=result["forecast_price_high"],
        forecast_date=result["forecast_date"],
        confidence=result["confidence"],
        model_used=result["model_used"],
        factors={f"factor_{i+1}": f for i, f in enumerate(result["factors"])},
        is_demo=provider.is_demo,
    )


@router.get("/compare", response_model=MandiComparisonResponse)
async def compare_mandis(
    _user: CurrentUser,
    crop: str = Query(...),
    district: Optional[str] = Query(None),
):
    """Compare current prices across all Gujarat mandis for a given crop."""
    provider = get_market_data_provider()
    mandis = await provider.compare_mandis(crop_name=crop, district=district)
    best = mandis[0] if mandis else {}
    return MandiComparisonResponse(
        mandis=mandis,
        best_mandi=best.get("mandi_name", ""),
        best_modal_price=best.get("modal_price", 0.0),
        is_demo=provider.is_demo,
    )


def _map_price(r: dict) -> MarketPriceResponse:
    from datetime import datetime
    return MarketPriceResponse(
        id=r.get("mandi_id", 0),
        mandi_name=r.get("mandi_name", ""),
        district=r.get("district", ""),
        crop_name=r.get("crop_name", ""),
        variety=r.get("variety"),
        min_price=r.get("min_price", 0),
        max_price=r.get("max_price", 0),
        modal_price=r.get("modal_price", 0),
        price_date=r.get("price_date", datetime.utcnow().isoformat()),
        is_demo=r.get("is_demo", True),
        trend=None,
    )
