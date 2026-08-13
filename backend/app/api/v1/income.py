"""Income analytics API router."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import CurrentUser, DBSession
from app.agents.income_agent import IncomeAnalyticsAgent
from app.models.models import Farmer, UserRole
from sqlalchemy import select

router = APIRouter(prefix="/income", tags=["income"])


async def _get_farmer_id(current_user, db) -> uuid.UUID:
    if current_user.role != UserRole.FARMER:
        raise HTTPException(403, "Only farmers can access income analytics.")
    result = await db.execute(select(Farmer).where(Farmer.user_id == current_user.id))
    farmer = result.scalar_one_or_none()
    if not farmer:
        raise HTTPException(404, "Farmer profile not found.")
    return farmer.id


@router.get("/summary")
async def income_summary(
    current_user: CurrentUser,
    db: DBSession,
    period: str = Query("season", pattern="^(season|year|month)$"),
):
    """Return full income analytics summary with AI insights."""
    farmer_id = await _get_farmer_id(current_user, db)
    agent = IncomeAnalyticsAgent()
    summary = await agent.generate_income_summary(
        farmer_id=farmer_id,
        db=db,
        period_label=period.title(),
    )
    return summary


@router.get("/transactions")
async def list_transactions(
    current_user: CurrentUser,
    db: DBSession,
    year: int | None = Query(None),
):
    """List farmer transactions."""
    farmer_id = await _get_farmer_id(current_user, db)
    agent = IncomeAnalyticsAgent()
    txns = await agent.get_transactions(farmer_id, db, year=year)
    return [
        {
            "id": str(t.id),
            "final_price": float(t.final_price),
            "quantity": float(t.quantity),
            "total_value": float(t.total_value),
            "status": t.status.value,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        }
        for t in txns
    ]
