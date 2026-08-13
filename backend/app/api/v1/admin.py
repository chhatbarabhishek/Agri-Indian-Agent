"""Admin dashboard API router."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from app.api.deps import CurrentUser, DBSession, RequireAdmin
from app.config.settings import get_settings
from app.models.models import Buyer, CropListing, Farmer, ListingStatus, Transaction, User
from app.schemas.schemas import AdminDashboardResponse

router = APIRouter(prefix="/admin", tags=["admin"])
settings = get_settings()


@router.get("/dashboard", response_model=AdminDashboardResponse, dependencies=[RequireAdmin])
async def admin_dashboard(db: DBSession):
    """Platform-wide KPIs for administrators."""
    total_farmers = (await db.execute(select(func.count(Farmer.id)))).scalar() or 0
    total_buyers = (await db.execute(select(func.count(Buyer.id)))).scalar() or 0
    active_listings = (
        await db.execute(
            select(func.count(CropListing.id)).where(CropListing.status == ListingStatus.ACTIVE)
        )
    ).scalar() or 0
    total_txns = (await db.execute(select(func.count(Transaction.id)))).scalar() or 0
    total_value = (await db.execute(select(func.sum(Transaction.total_value)))).scalar() or 0.0

    return AdminDashboardResponse(
        total_farmers=total_farmers,
        total_buyers=total_buyers,
        active_listings=active_listings,
        total_transactions=total_txns,
        total_market_value=float(total_value),
        most_traded_crop="Cotton",  # Simplified — extend with real query
        most_active_mandi="Rajkot",
        demo_mode=settings.DEMO_MODE,
    )


@router.get("/users", dependencies=[RequireAdmin])
async def list_users(db: DBSession, page: int = 1, size: int = 50):
    """List all platform users."""
    offset = (page - 1) * size
    result = await db.execute(
        select(User).where(User.deleted_at.is_(None)).offset(offset).limit(size)
    )
    users = result.scalars().all()
    return [
        {
            "id": str(u.id),
            "email": u.email,
            "role": u.role.value,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]
