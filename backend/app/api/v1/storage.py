"""Storage advisor API router."""
from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser
from app.agents.storage_agent import StorageAdvisorAgent
from app.schemas.schemas import StorageAdviceRequest, StorageAdviceResponse

router = APIRouter(prefix="/storage", tags=["storage"])


@router.post("/advice", response_model=StorageAdviceResponse)
async def get_storage_advice(
    req: StorageAdviceRequest,
    current_user: CurrentUser,
):
    """Get AI sell/wait/store recommendation for a crop holding."""
    agent = StorageAdvisorAgent()
    result = await agent.advise(
        crop=_crop_name(req.crop_id),
        mandi_id=req.mandi_id,
        quantity_qtl=req.quantity_qtl,
        urgency=req.urgency,
        risk_tolerance=req.risk_tolerance,
        days_can_store=req.days_can_store,
        cost_per_day_per_qtl=req.cost_per_day_per_qtl,
    )
    # Build response — fill missing optional fields with defaults
    return StorageAdviceResponse(
        recommendation=result.get("recommendation", "SELL"),
        confidence=result.get("confidence", 0.5),
        current_price=result.get("current_price", 0.0),
        forecast_range_low=result.get("forecast_price_low", 0.0),
        forecast_range_high=result.get("forecast_price_high", 0.0),
        estimated_storage_cost=result.get("estimated_storage_cost", 0.0),
        expected_additional_return=result.get("expected_additional_return", 0.0),
        reasoning=result.get("reasoning", []),
        risks=result.get("risks", []),
        disclaimer=result.get("disclaimer", "AI recommendation is advisory. Final decision remains with the farmer."),
        is_demo=result.get("is_demo", True),
    )


def _crop_name(crop_id: int) -> str:
    """Map crop_id to crop name. Simplified; replace with DB lookup in production."""
    return {1: "Cotton", 2: "Groundnut"}.get(crop_id, "Cotton")
