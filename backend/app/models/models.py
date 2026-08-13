"""
SQLAlchemy ORM models for the Cotton & Groundnut Market Linkage Platform.
All tables include created_at / updated_at. Soft-delete uses deleted_at where appropriate.
"""
import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy import JSON, Uuid

# Use JSONB on PostgreSQL, plain JSON on all other databases (e.g. SQLite)
def _resolve_jsonb():
    """Return JSONB when running on PostgreSQL, JSON otherwise."""
    try:
        import os
        db_url = os.environ.get("DATABASE_URL", "sqlite")
        if "postgresql" in db_url:
            from sqlalchemy.dialects.postgresql import JSONB as _JSONB
            return _JSONB
    except Exception:
        pass
    return JSON

JSONB = _resolve_jsonb()

# Cross-database UUID type (works on SQLite and PostgreSQL)
UUID = Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


# ─────────────────────────────────────────────────────────────
# Enumerations
# ─────────────────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    FARMER = "FARMER"
    BUYER = "BUYER"
    ADMIN = "ADMIN"


class ListingStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    SOLD = "SOLD"
    EXPIRED = "EXPIRED"
    WITHDRAWN = "WITHDRAWN"


class OfferStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"
    EXPIRED = "EXPIRED"


class TransactionStatus(str, enum.Enum):
    INITIATED = "INITIATED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    DISPUTED = "DISPUTED"


class QualityGrade(str, enum.Enum):
    A = "A"
    B = "B"
    C = "C"
    UNGRADED = "UNGRADED"


class RecommendationType(str, enum.Enum):
    SELL = "SELL"
    WAIT = "WAIT"
    STORE = "STORE"


class AgentType(str, enum.Enum):
    MANDI = "MANDI"
    BUYER_MATCHING = "BUYER_MATCHING"
    STORAGE = "STORAGE"
    QUALITY = "QUALITY"
    INCOME = "INCOME"
    ORCHESTRATOR = "ORCHESTRATOR"


class IncomeType(str, enum.Enum):
    SALE = "SALE"
    EXPENSE = "EXPENSE"


class NotificationType(str, enum.Enum):
    BUYER_MATCH = "BUYER_MATCH"
    PRICE_ALERT = "PRICE_ALERT"
    OFFER_RECEIVED = "OFFER_RECEIVED"
    OFFER_ACCEPTED = "OFFER_ACCEPTED"
    OFFER_REJECTED = "OFFER_REJECTED"
    STORAGE_UPDATE = "STORAGE_UPDATE"
    FORECAST_CHANGE = "FORECAST_CHANGE"
    SYSTEM = "SYSTEM"


# ─────────────────────────────────────────────────────────────
# Mixins
# ─────────────────────────────────────────────────────────────

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class SoftDeleteMixin:
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None


# ─────────────────────────────────────────────────────────────
# Core User Tables
# ─────────────────────────────────────────────────────────────

class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    phone: Mapped[str | None] = mapped_column(String(15), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    lang_pref: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    farmer_profile: Mapped["Farmer | None"] = relationship(back_populates="user", uselist=False)
    buyer_profile: Mapped["Buyer | None"] = relationship(back_populates="user", uselist=False)
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="user")

    __table_args__ = (Index("ix_users_role_active", "role", "is_active"),)


class Farmer(Base, TimestampMixin):
    __tablename__ = "farmers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    village: Mapped[str | None] = mapped_column(String(100), nullable=True)
    taluka: Mapped[str | None] = mapped_column(String(100), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_land_acres: Mapped[float | None] = mapped_column(Numeric(8, 2), nullable=True)
    aadhaar_last4: Mapped[str | None] = mapped_column(String(4), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="farmer_profile")
    farms: Mapped[list["Farm"]] = relationship(back_populates="farmer")
    listings: Mapped[list["CropListing"]] = relationship(back_populates="farmer")
    income_records: Mapped[list["IncomeRecord"]] = relationship(back_populates="farmer")
    storage_records: Mapped[list["StorageRecord"]] = relationship(back_populates="farmer")
    ai_recommendations: Mapped[list["AIRecommendation"]] = relationship(back_populates="farmer")


class Buyer(Base, TimestampMixin):
    __tablename__ = "buyers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)
    org_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_person: Mapped[str | None] = mapped_column(String(150), nullable=True)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="Gujarat", nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    gst_number: Mapped[str | None] = mapped_column(String(15), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rating: Mapped[float] = mapped_column(Numeric(3, 2), default=0.0, nullable=False)
    total_transactions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="buyer_profile")
    offers: Mapped[list["BuyerOffer"]] = relationship(back_populates="buyer")
    matches: Mapped[list["Match"]] = relationship(back_populates="buyer")


# ─────────────────────────────────────────────────────────────
# Agricultural Data Tables
# ─────────────────────────────────────────────────────────────

class Farm(Base, TimestampMixin):
    __tablename__ = "farms"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    area_acres: Mapped[float] = mapped_column(Numeric(8, 2), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    village: Mapped[str | None] = mapped_column(String(100), nullable=True)
    soil_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    irrigation: Mapped[bool] = mapped_column(Boolean, default=False)

    farmer: Mapped["Farmer"] = relationship(back_populates="farms")


class Crop(Base, TimestampMixin):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    local_name: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Gujarati name
    variety: Mapped[str | None] = mapped_column(String(100), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., "fiber", "oilseed"
    season: Mapped[str | None] = mapped_column(String(50), nullable=True)  # kharif/rabi/zaid
    unit: Mapped[str] = mapped_column(String(20), default="quintal", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    listings: Mapped[list["CropListing"]] = relationship(back_populates="crop")
    market_prices: Mapped[list["MarketPrice"]] = relationship(back_populates="crop")

    __table_args__ = (Index("ix_crops_name_variety", "name", "variety"),)


class Mandi(Base, TimestampMixin):
    __tablename__ = "mandis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="Gujarat", nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    market_prices: Mapped[list["MarketPrice"]] = relationship(back_populates="mandi")
    price_history: Mapped[list["PriceHistory"]] = relationship(back_populates="mandi")
    price_forecasts: Mapped[list["PriceForecast"]] = relationship(back_populates="mandi")

    __table_args__ = (Index("ix_mandis_district", "district"),)


class MarketPrice(Base, TimestampMixin):
    __tablename__ = "market_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mandi_id: Mapped[int] = mapped_column(ForeignKey("mandis.id"), nullable=False)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id"), nullable=False)
    min_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    max_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    modal_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    price_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)

    mandi: Mapped["Mandi"] = relationship(back_populates="market_prices")
    crop: Mapped["Crop"] = relationship(back_populates="market_prices")

    __table_args__ = (
        Index("ix_mp_mandi_crop_date", "mandi_id", "crop_id", "price_date"),
    )


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mandi_id: Mapped[int] = mapped_column(ForeignKey("mandis.id"), nullable=False)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id"), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)

    mandi: Mapped["Mandi"] = relationship(back_populates="price_history")

    __table_args__ = (
        Index("ix_ph_mandi_crop_date", "mandi_id", "crop_id", "recorded_at"),
    )


class PriceForecast(Base, TimestampMixin):
    __tablename__ = "price_forecasts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mandi_id: Mapped[int] = mapped_column(ForeignKey("mandis.id"), nullable=False)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id"), nullable=False)
    forecast_price_low: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    forecast_price_high: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    forecast_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    model_used: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)  # 0–1
    factors: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)

    mandi: Mapped["Mandi"] = relationship(back_populates="price_forecasts")


# ─────────────────────────────────────────────────────────────
# Marketplace Tables
# ─────────────────────────────────────────────────────────────

class CropListing(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "crop_listings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id"), nullable=False)
    quantity_qtl: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    quality_grade: Mapped[QualityGrade] = mapped_column(Enum(QualityGrade), default=QualityGrade.UNGRADED)
    expected_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[ListingStatus] = mapped_column(Enum(ListingStatus), default=ListingStatus.ACTIVE)
    harvest_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    available_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    district: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    farmer: Mapped["Farmer"] = relationship(back_populates="listings")
    crop: Mapped["Crop"] = relationship(back_populates="listings")
    offers: Mapped[list["BuyerOffer"]] = relationship(back_populates="listing")
    matches: Mapped[list["Match"]] = relationship(back_populates="listing")
    quality_assessments: Mapped[list["CropQualityAssessment"]] = relationship(back_populates="listing")
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="listing")

    __table_args__ = (
        Index("ix_cl_farmer_status", "farmer_id", "status"),
        Index("ix_cl_crop_status", "crop_id", "status"),
    )


class BuyerOffer(Base, TimestampMixin):
    __tablename__ = "buyer_offers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    buyer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("buyers.id"), nullable=False)
    listing_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("crop_listings.id"), nullable=False)
    offered_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[OfferStatus] = mapped_column(Enum(OfferStatus), default=OfferStatus.PENDING)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)

    buyer: Mapped["Buyer"] = relationship(back_populates="offers")
    listing: Mapped["CropListing"] = relationship(back_populates="offers")


class Match(Base, TimestampMixin):
    __tablename__ = "matches"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    listing_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("crop_listings.id"), nullable=False)
    buyer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("buyers.id"), nullable=False)
    score: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)
    reasons: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)

    listing: Mapped["CropListing"] = relationship(back_populates="matches")
    buyer: Mapped["Buyer"] = relationship(back_populates="matches")


class Transaction(Base, TimestampMixin):
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    listing_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("crop_listings.id"), nullable=False)
    buyer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("buyers.id"), nullable=False)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    final_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    total_value: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(Enum(TransactionStatus), default=TransactionStatus.INITIATED)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    listing: Mapped["CropListing"] = relationship(back_populates="transactions")


# ─────────────────────────────────────────────────────────────
# AI & Analytics Tables
# ─────────────────────────────────────────────────────────────

class CropQualityAssessment(Base, TimestampMixin):
    __tablename__ = "crop_quality_assessments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    listing_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("crop_listings.id"), nullable=True)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    crop_name: Mapped[str] = mapped_column(String(100), nullable=False)
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    grade: Mapped[QualityGrade] = mapped_column(Enum(QualityGrade), nullable=False)
    confidence: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)
    observations: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    model_version: Mapped[str] = mapped_column(String(50), default="stub-v1")
    disclaimer: Mapped[str] = mapped_column(
        Text,
        default="AI-assisted visual estimation only. Official grading/testing required for commercial transactions.",
    )
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)

    listing: Mapped["CropListing | None"] = relationship(back_populates="quality_assessments")


class StorageRecord(Base, TimestampMixin):
    __tablename__ = "storage_records"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    listing_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("crop_listings.id"), nullable=True)
    location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cost_per_day: Mapped[float] = mapped_column(Numeric(8, 2), nullable=False, default=0.0)
    total_cost: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0.0)

    farmer: Mapped["Farmer"] = relationship(back_populates="storage_records")


class IncomeRecord(Base, TimestampMixin):
    __tablename__ = "income_records"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    transaction_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("transactions.id"), nullable=True)
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    type: Mapped[IncomeType] = mapped_column(Enum(IncomeType), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    crop_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    farmer: Mapped["Farmer"] = relationship(back_populates="income_records")

    __table_args__ = (Index("ix_ir_farmer_date", "farmer_id", "recorded_at"),)


class AIRecommendation(Base, TimestampMixin):
    __tablename__ = "ai_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    farmer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("farmers.id"), nullable=False)
    agent_type: Mapped[AgentType] = mapped_column(Enum(AgentType), nullable=False)
    recommendation: Mapped[str] = mapped_column(String(20), nullable=False)
    confidence: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)
    reasoning: Mapped[list[Any]] = mapped_column(JSONB, default=list)
    risks: Mapped[list[Any]] = mapped_column(JSONB, default=list)
    data_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    disclaimer: Mapped[str] = mapped_column(
        String(300),
        default="AI recommendation is advisory. Final decision remains with the farmer.",
    )

    farmer: Mapped["Farmer"] = relationship(back_populates="ai_recommendations")


# ─────────────────────────────────────────────────────────────
# Notification & Chat Tables
# ─────────────────────────────────────────────────────────────

class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    type: Mapped[NotificationType] = mapped_column(Enum(NotificationType), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    extra_data: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)

    user: Mapped["User"] = relationship(back_populates="notifications")

    __table_args__ = (Index("ix_notif_user_read", "user_id", "is_read"),)


class ChatSession(Base, TimestampMixin):
    __tablename__ = "chat_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    lang: Mapped[str] = mapped_column(String(5), default="en")
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(back_populates="session")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("chat_sessions.id"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant | tool
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tool_calls: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session: Mapped["ChatSession"] = relationship(back_populates="messages")


# ─────────────────────────────────────────────────────────────
# Audit / Logging Tables
# ─────────────────────────────────────────────────────────────

class AgentLog(Base):
    __tablename__ = "agent_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    action: Mapped[str] = mapped_column(String(200), nullable=False)
    inputs: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    outputs: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (Index("ix_al_agent_created", "agent_name", "created_at"),)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(200), nullable=False)
    resource: Mapped[str] = mapped_column(String(200), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User | None"] = relationship(back_populates="audit_logs")

    __table_args__ = (Index("ix_audit_user_action", "user_id", "action"),)
