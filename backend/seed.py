"""
Database seeder — creates all tables and inserts demo data.
Run from the backend/ directory:
    python seed.py
"""
import asyncio
import os
import sys

# ── Inline env for zero-config local run ─────────────────────
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./agriplatform.db")
os.environ.setdefault("SECRET_KEY", "local-dev-secret-key")
os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("MARKET_DATA_PROVIDER", "demo")
os.environ.setdefault("DEMO_FARMER_EMAIL", "demo.farmer@agriplatform.in")
os.environ.setdefault("DEMO_FARMER_PASSWORD", "Demo@1234")
os.environ.setdefault("DEMO_BUYER_EMAIL", "demo.buyer@agriplatform.in")
os.environ.setdefault("DEMO_BUYER_PASSWORD", "Demo@1234")
os.environ.setdefault("DEMO_ADMIN_EMAIL", "admin@agriplatform.in")
os.environ.setdefault("DEMO_ADMIN_PASSWORD", "Admin@1234")
os.environ.setdefault("CORS_ORIGINS", "http://localhost:5173")
os.environ.setdefault("IBM_WATSONX_APIKEY", "")
os.environ.setdefault("IBM_WATSONX_PROJECT_ID", "")

# ── Run seed logic ────────────────────────────────────────────
# Add the parent scripts directory to path so we can import the seeder
sys.path.insert(0, os.path.dirname(__file__))

async def seed():
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from app.database.session import Base
    from app.models.models import (
        Buyer, Crop, CropListing, Farmer, IncomeRecord, IncomeType,
        ListingStatus, Mandi, MarketPrice, Notification, NotificationType,
        QualityGrade, Transaction, TransactionStatus, User, UserRole,
    )
    from app.utils.security import hash_password
    from app.config.settings import get_settings

    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL, echo=False,
                                  connect_args={"check_same_thread": False})

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[OK] Tables created.")

    AsyncSession = async_sessionmaker(engine, expire_on_commit=False)
    async with AsyncSession() as session:
        # Check if already seeded
        from sqlalchemy import select, text
        result = await session.execute(text("SELECT COUNT(*) FROM users"))
        count = result.scalar()
        if count and count > 0:
            print(f"[INFO] Database already has {count} user(s). Skipping seed.")
            print(f"   Farmer: {settings.DEMO_FARMER_EMAIL} / {settings.DEMO_FARMER_PASSWORD}")
            print(f"   Buyer:  {settings.DEMO_BUYER_EMAIL} / {settings.DEMO_BUYER_PASSWORD}")
            print(f"   Admin:  {settings.DEMO_ADMIN_EMAIL} / {settings.DEMO_ADMIN_PASSWORD}")
            return

        # ── Crops ──────────────────────────────────────────────
        crops = [
            Crop(name="Cotton",    local_name="કપાસ",  variety="Bt Cotton", category="fiber",   season="kharif", unit="quintal"),
            Crop(name="Cotton",    local_name="કપાસ",  variety="Shankar-6", category="fiber",   season="kharif", unit="quintal"),
            Crop(name="Groundnut", local_name="મગફળી", variety="Bold",      category="oilseed", season="kharif", unit="quintal"),
            Crop(name="Groundnut", local_name="મગફળી", variety="Java",      category="oilseed", season="kharif", unit="quintal"),
        ]
        session.add_all(crops)
        await session.flush()

        # ── Mandis ─────────────────────────────────────────────
        mandi_data = [
            ("Rajkot",       "Rajkot",        22.3039, 70.8022),
            ("Gondal",       "Rajkot",        21.9608, 70.5294),
            ("Morbi",        "Morbi",         22.8177, 70.8370),
            ("Amreli",       "Amreli",        21.6025, 71.2218),
            ("Bhavnagar",    "Bhavnagar",     21.7645, 72.1519),
            ("Junagadh",     "Junagadh",      21.5222, 70.4579),
            ("Jamnagar",     "Jamnagar",      22.4707, 70.0577),
            ("Surendranagar","Surendranagar", 22.7276, 71.6485),
            ("Botad",        "Botad",         22.1693, 71.6670),
            ("Porbandar",    "Porbandar",     21.6425, 69.6030),
        ]
        mandis = [Mandi(name=n, district=d, latitude=lat, longitude=lon)
                  for n, d, lat, lon in mandi_data]
        session.add_all(mandis)
        await session.flush()

        # ── Demo Farmer ────────────────────────────────────────
        farmer_user = User(
            email=settings.DEMO_FARMER_EMAIL,
            password_hash=hash_password(settings.DEMO_FARMER_PASSWORD),
            role=UserRole.FARMER, is_active=True, lang_pref="gu",
        )
        session.add(farmer_user)
        await session.flush()

        farmer = Farmer(
            user_id=farmer_user.id, full_name="Ramanbhai Patel",
            district="Rajkot", village="Kotda Sangani", taluka="Kotda Sangani",
            latitude=22.3500, longitude=70.7800, total_land_acres=12.5,
        )
        session.add(farmer)
        await session.flush()

        # ── Demo Buyer ─────────────────────────────────────────
        buyer_user = User(
            email=settings.DEMO_BUYER_EMAIL,
            password_hash=hash_password(settings.DEMO_BUYER_PASSWORD),
            role=UserRole.BUYER, is_active=True, lang_pref="en",
        )
        session.add(buyer_user)
        await session.flush()

        buyer = Buyer(
            user_id=buyer_user.id, org_name="Rajkot Cotton Mills Pvt Ltd",
            contact_person="Suresh Shah", district="Rajkot", state="Gujarat",
            latitude=22.3039, longitude=70.8022,
            is_verified=True, rating=4.5, total_transactions=47,
        )
        session.add(buyer)
        await session.flush()

        # ── Admin ──────────────────────────────────────────────
        session.add(User(
            email=settings.DEMO_ADMIN_EMAIL,
            password_hash=hash_password(settings.DEMO_ADMIN_PASSWORD),
            role=UserRole.ADMIN, is_active=True, lang_pref="en",
        ))

        # ── Additional buyers ──────────────────────────────────
        extra = [
            ("Gondal Agro Traders",         "Rajkot",        21.9608, 70.5294, 4.2, True),
            ("Bhavnagar Export House",       "Bhavnagar",     21.7645, 72.1519, 3.9, True),
            ("Gujarat Cotton Co-op",         "Surendranagar", 22.7276, 71.6485, 4.7, True),
            ("Amreli Groundnut Processors",  "Amreli",        21.6025, 71.2218, 4.1, False),
            ("Junagadh Oil Mills",           "Junagadh",      21.5222, 70.4579, 3.8, False),
        ]
        for org, dist, lat, lon, rating, verified in extra:
            bu = User(email=f"{org.lower().replace(' ','.')}@demo.agri",
                      password_hash=hash_password("Demo@1234"),
                      role=UserRole.BUYER, is_active=True)
            session.add(bu)
            await session.flush()
            session.add(Buyer(user_id=bu.id, org_name=org, district=dist,
                              state="Gujarat", latitude=lat, longitude=lon,
                              is_verified=verified, rating=rating, total_transactions=10))
        await session.flush()

        # ── Sample listings ────────────────────────────────────
        from datetime import datetime, timedelta, timezone
        now = datetime.now(timezone.utc)
        listing1 = CropListing(
            farmer_id=farmer.id, crop_id=crops[0].id,
            quantity_qtl=50.0, quality_grade=QualityGrade.A,
            expected_price=7500.0, harvest_date=now - timedelta(days=10),
            available_from=now, location="Kotda Sangani", district="Rajkot",
            description="Good quality Bt Cotton, well dried, minimal contamination.",
            status=ListingStatus.ACTIVE,
        )
        listing2 = CropListing(
            farmer_id=farmer.id, crop_id=crops[2].id,
            quantity_qtl=30.0, quality_grade=QualityGrade.B,
            expected_price=6000.0, harvest_date=now - timedelta(days=5),
            available_from=now, location="Kotda Sangani", district="Rajkot",
            description="Bold variety groundnut, Grade B, cleaned and sorted.",
            status=ListingStatus.ACTIVE,
        )
        session.add_all([listing1, listing2])
        await session.flush()

        # ── Sample transaction + income ────────────────────────
        txn = Transaction(
            listing_id=listing1.id, buyer_id=buyer.id, farmer_id=farmer.id,
            final_price=7350.0, quantity=20.0, total_value=147000.0,
            status=TransactionStatus.COMPLETED, completed_at=now - timedelta(days=3),
        )
        session.add(txn)
        await session.flush()

        session.add(IncomeRecord(
            farmer_id=farmer.id, transaction_id=txn.id, amount=147000.0,
            type=IncomeType.SALE, category="Cotton Sale", crop_name="Cotton",
            description="Cotton sale to Rajkot Cotton Mills", recorded_at=txn.completed_at,
        ))
        session.add(IncomeRecord(
            farmer_id=farmer.id, amount=5000.0, type=IncomeType.EXPENSE,
            category="Transportation", crop_name="Cotton",
            description="Transport cost to Rajkot mandi", recorded_at=txn.completed_at,
        ))

        # ── Notification ───────────────────────────────────────
        session.add(Notification(
            user_id=farmer_user.id, type=NotificationType.BUYER_MATCH,
            title="New Buyer Match Found!",
            body="Rajkot Cotton Mills Pvt Ltd is interested in your cotton listing. Match score: 91%",
            is_read=False,
        ))

        await session.commit()
        print("[OK] Demo seed data inserted successfully.")
        print(f"   Farmer: {settings.DEMO_FARMER_EMAIL} / {settings.DEMO_FARMER_PASSWORD}")
        print(f"   Buyer:  {settings.DEMO_BUYER_EMAIL} / {settings.DEMO_BUYER_PASSWORD}")
        print(f"   Admin:  {settings.DEMO_ADMIN_EMAIL} / {settings.DEMO_ADMIN_PASSWORD}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
