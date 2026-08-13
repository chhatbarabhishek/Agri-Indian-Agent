"""
Database seeding script.
Populates demo data: Gujarat mandis, crops, sample users, farmers, buyers,
market prices, listings, and transactions.

Usage:
    cd backend
    python ../../scripts/seed_database.py

Or via Docker:
    docker-compose exec backend python /app/scripts/seed_database.py
"""
import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/agriplatform",
)

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSession = async_sessionmaker(engine, expire_on_commit=False)


async def seed():
    from app.models.models import (
        Base,
        Buyer,
        CropListing,
        Crop,
        Farmer,
        IncomeRecord,
        IncomeType,
        ListingStatus,
        Mandi,
        MarketPrice,
        Notification,
        NotificationType,
        QualityGrade,
        Transaction,
        TransactionStatus,
        User,
        UserRole,
    )
    from app.utils.security import hash_password

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSession() as session:
        # ── Crops ──────────────────────────────────────────────
        crops = [
            Crop(name="Cotton",    local_name="કપાસ",   variety="Bt Cotton",  category="fiber",   season="kharif", unit="quintal"),
            Crop(name="Cotton",    local_name="કપાસ",   variety="Shankar-6",  category="fiber",   season="kharif", unit="quintal"),
            Crop(name="Groundnut", local_name="મગફળી", variety="Bold",       category="oilseed", season="kharif", unit="quintal"),
            Crop(name="Groundnut", local_name="મગફળી", variety="Java",       category="oilseed", season="kharif", unit="quintal"),
            Crop(name="Groundnut", local_name="મગફળી", variety="TG-37A",     category="oilseed", season="rabi",   unit="quintal"),
        ]
        session.add_all(crops)
        await session.flush()

        # ── Mandis ─────────────────────────────────────────────
        mandi_data = [
            ("Rajkot",      "Rajkot",       22.3039, 70.8022),
            ("Gondal",      "Rajkot",       21.9608, 70.5294),
            ("Morbi",       "Morbi",        22.8177, 70.8370),
            ("Amreli",      "Amreli",       21.6025, 71.2218),
            ("Bhavnagar",   "Bhavnagar",    21.7645, 72.1519),
            ("Junagadh",    "Junagadh",     21.5222, 70.4579),
            ("Jamnagar",    "Jamnagar",     22.4707, 70.0577),
            ("Surendranagar","Surendranagar",22.7276, 71.6485),
            ("Botad",       "Botad",        22.1693, 71.6670),
            ("Porbandar",   "Porbandar",    21.6425, 69.6030),
        ]
        mandis = [
            Mandi(name=n, district=d, latitude=lat, longitude=lon)
            for n, d, lat, lon in mandi_data
        ]
        session.add_all(mandis)
        await session.flush()

        # ── Demo Users / Farmers / Buyers ──────────────────────
        from app.config.settings import get_settings
        s = get_settings()

        # Demo farmer
        farmer_user = User(
            email=s.DEMO_FARMER_EMAIL,
            password_hash=hash_password(s.DEMO_FARMER_PASSWORD),
            role=UserRole.FARMER,
            is_active=True,
            lang_pref="gu",
        )
        session.add(farmer_user)
        await session.flush()

        farmer = Farmer(
            user_id=farmer_user.id,
            full_name="Ramanbhai Patel",
            district="Rajkot",
            village="Kotda Sangani",
            taluka="Kotda Sangani",
            latitude=22.3500,
            longitude=70.7800,
            total_land_acres=12.5,
        )
        session.add(farmer)
        await session.flush()

        # Demo buyer
        buyer_user = User(
            email=s.DEMO_BUYER_EMAIL,
            password_hash=hash_password(s.DEMO_BUYER_PASSWORD),
            role=UserRole.BUYER,
            is_active=True,
            lang_pref="en",
        )
        session.add(buyer_user)
        await session.flush()

        buyer = Buyer(
            user_id=buyer_user.id,
            org_name="Rajkot Cotton Mills Pvt Ltd",
            contact_person="Suresh Shah",
            district="Rajkot",
            state="Gujarat",
            latitude=22.3039,
            longitude=70.8022,
            is_verified=True,
            rating=4.5,
            total_transactions=47,
        )
        session.add(buyer)
        await session.flush()

        # Admin user
        admin_user = User(
            email=s.DEMO_ADMIN_EMAIL,
            password_hash=hash_password(s.DEMO_ADMIN_PASSWORD),
            role=UserRole.ADMIN,
            is_active=True,
            lang_pref="en",
        )
        session.add(admin_user)

        # Additional buyers for demo matching
        extra_buyers_data = [
            ("Gondal Agro Traders",         "Rajkot",        21.9608, 70.5294, 4.2, True),
            ("Bhavnagar Export House",      "Bhavnagar",     21.7645, 72.1519, 3.9, True),
            ("Gujarat Cotton Co-op",        "Surendranagar", 22.7276, 71.6485, 4.7, True),
            ("Amreli Groundnut Processors", "Amreli",        21.6025, 71.2218, 4.1, False),
            ("Junagadh Oil Mills",          "Junagadh",      21.5222, 70.4579, 3.8, False),
        ]
        for org, dist, lat, lon, rating, verified in extra_buyers_data:
            bu = User(
                email=f"{org.lower().replace(' ', '.')}@demo.agri",
                password_hash=hash_password("Demo@1234"),
                role=UserRole.BUYER,
                is_active=True,
            )
            session.add(bu)
            await session.flush()
            session.add(Buyer(
                user_id=bu.id,
                org_name=org,
                district=dist,
                state="Gujarat",
                latitude=lat,
                longitude=lon,
                is_verified=verified,
                rating=rating,
                total_transactions=10,
            ))
        await session.flush()

        # ── Sample Crop Listings ───────────────────────────────
        cotton_crop = crops[0]
        groundnut_crop = crops[2]

        listing1 = CropListing(
            farmer_id=farmer.id,
            crop_id=cotton_crop.id,
            quantity_qtl=50.0,
            quality_grade=QualityGrade.A,
            expected_price=7500.0,
            harvest_date=datetime.now(timezone.utc) - timedelta(days=10),
            available_from=datetime.now(timezone.utc),
            location="Kotda Sangani",
            district="Rajkot",
            description="Good quality Bt Cotton, well dried, minimal contamination.",
            status=ListingStatus.ACTIVE,
        )
        listing2 = CropListing(
            farmer_id=farmer.id,
            crop_id=groundnut_crop.id,
            quantity_qtl=30.0,
            quality_grade=QualityGrade.B,
            expected_price=6000.0,
            harvest_date=datetime.now(timezone.utc) - timedelta(days=5),
            available_from=datetime.now(timezone.utc),
            location="Kotda Sangani",
            district="Rajkot",
            description="Bold variety groundnut, Grade B, cleaned and sorted.",
            status=ListingStatus.ACTIVE,
        )
        session.add_all([listing1, listing2])
        await session.flush()

        # ── Sample Market Prices ───────────────────────────────
        from app.services.market_data.demo import _generate_price, BASE_PRICES
        today = datetime.now(timezone.utc)
        for mandi in mandis[:5]:
            for crop_obj, crop_key in [(cotton_crop, "Cotton"), (groundnut_crop, "Groundnut")]:
                prices = _generate_price(BASE_PRICES[crop_key], mandi.id, crop_key, today)
                session.add(MarketPrice(
                    mandi_id=mandi.id,
                    crop_id=crop_obj.id,
                    min_price=prices["min_price"],
                    max_price=prices["max_price"],
                    modal_price=prices["modal_price"],
                    price_date=today,
                    is_demo=True,
                    source="DEMO",
                ))

        # ── Sample Transaction ─────────────────────────────────
        txn = Transaction(
            listing_id=listing1.id,
            buyer_id=buyer.id,
            farmer_id=farmer.id,
            final_price=7350.0,
            quantity=20.0,
            total_value=147000.0,
            status=TransactionStatus.COMPLETED,
            completed_at=datetime.now(timezone.utc) - timedelta(days=3),
        )
        session.add(txn)
        await session.flush()

        # ── Income Records ─────────────────────────────────────
        session.add(IncomeRecord(
            farmer_id=farmer.id,
            transaction_id=txn.id,
            amount=147000.0,
            type=IncomeType.SALE,
            category="Cotton Sale",
            crop_name="Cotton",
            description="Cotton sale to Rajkot Cotton Mills",
            recorded_at=txn.completed_at,
        ))
        session.add(IncomeRecord(
            farmer_id=farmer.id,
            amount=5000.0,
            type=IncomeType.EXPENSE,
            category="Transportation",
            crop_name="Cotton",
            description="Transport cost to Rajkot mandi",
            recorded_at=txn.completed_at,
        ))

        # ── Demo Notification ──────────────────────────────────
        session.add(Notification(
            user_id=farmer_user.id,
            type=NotificationType.BUYER_MATCH,
            title="New Buyer Match Found!",
            body="Rajkot Cotton Mills Pvt Ltd is interested in your cotton listing. Match score: 91%",
            is_read=False,
        ))

        await session.commit()
        print("✅ Demo seed data inserted successfully.")
        print(f"   Farmer login: {s.DEMO_FARMER_EMAIL} / {s.DEMO_FARMER_PASSWORD}")
        print(f"   Buyer login:  {s.DEMO_BUYER_EMAIL} / {s.DEMO_BUYER_PASSWORD}")
        print(f"   Admin login:  {s.DEMO_ADMIN_EMAIL} / {s.DEMO_ADMIN_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(seed())
