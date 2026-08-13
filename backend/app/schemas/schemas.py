"""
Pydantic schemas for request / response validation.
Grouped by domain: auth, farmers, buyers, prices, listings, offers, quality, storage, income, chat.
"""
import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# ─────────────────────────────────────────────────────────────
# Common
# ─────────────────────────────────────────────────────────────

class MessageResponse(BaseModel):
    message: str


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)


# ─────────────────────────────────────────────────────────────
# Auth
# ─────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    role: str = Field(pattern="^(FARMER|BUYER)$")
    full_name: str = Field(min_length=2, max_length=150)
    phone: Optional[str] = Field(None, pattern=r"^\+?[0-9]{10,15}$")
    district: str = Field(min_length=2, max_length=100)
    lang_pref: str = Field("en", pattern="^(en|gu)$")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_id: str


class RefreshRequest(BaseModel):
    refresh_token: str


# ─────────────────────────────────────────────────────────────
# User / Farmer / Buyer
# ─────────────────────────────────────────────────────────────

class FarmerProfileResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    district: str
    village: Optional[str]
    taluka: Optional[str]
    total_land_acres: Optional[float]

    class Config:
        from_attributes = True


class BuyerProfileResponse(BaseModel):
    id: uuid.UUID
    org_name: str
    contact_person: Optional[str]
    district: str
    state: str
    is_verified: bool
    rating: float
    total_transactions: int

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    role: str
    is_active: bool
    lang_pref: str
    created_at: datetime
    farmer_profile: Optional[FarmerProfileResponse]
    buyer_profile: Optional[BuyerProfileResponse]

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────────────────────
# Market Prices
# ─────────────────────────────────────────────────────────────

class MarketPriceResponse(BaseModel):
    id: int
    mandi_name: str
    district: str
    crop_name: str
    variety: Optional[str]
    min_price: float
    max_price: float
    modal_price: float
    price_date: datetime
    is_demo: bool
    trend: Optional[str] = None  # UP | DOWN | STABLE — computed

    class Config:
        from_attributes = True


class PriceForecastResponse(BaseModel):
    crop_name: str
    mandi_name: str
    forecast_price_low: float
    forecast_price_high: float
    forecast_date: datetime
    confidence: float
    model_used: str
    factors: dict[str, Any]
    is_demo: bool
    disclaimer: str = "AI forecast — not a guaranteed market outcome."


class MandiComparisonResponse(BaseModel):
    mandis: list[dict[str, Any]]
    best_mandi: str
    best_modal_price: float
    is_demo: bool


# ─────────────────────────────────────────────────────────────
# Crop Listings
# ─────────────────────────────────────────────────────────────

class CreateListingRequest(BaseModel):
    crop_id: int
    quantity_qtl: float = Field(gt=0)
    quality_grade: str = Field("UNGRADED", pattern="^(A|B|C|UNGRADED)$")
    expected_price: float = Field(gt=0)
    harvest_date: Optional[datetime] = None
    available_from: Optional[datetime] = None
    location: Optional[str] = Field(None, max_length=200)
    district: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)


class ListingResponse(BaseModel):
    id: uuid.UUID
    farmer_id: uuid.UUID
    crop_name: str
    variety: Optional[str]
    quantity_qtl: float
    quality_grade: str
    expected_price: float
    status: str
    harvest_date: Optional[datetime]
    available_from: Optional[datetime]
    location: Optional[str]
    district: Optional[str]
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────────────────────
# Buyer Offers
# ─────────────────────────────────────────────────────────────

class CreateOfferRequest(BaseModel):
    listing_id: uuid.UUID
    offered_price: float = Field(gt=0)
    quantity: float = Field(gt=0)
    deadline: Optional[datetime] = None
    message: Optional[str] = Field(None, max_length=500)


class OfferResponse(BaseModel):
    id: uuid.UUID
    buyer_id: uuid.UUID
    listing_id: uuid.UUID
    offered_price: float
    quantity: float
    deadline: Optional[datetime]
    status: str
    message: Optional[str]
    created_at: datetime
    buyer_org: Optional[str]

    class Config:
        from_attributes = True


class UpdateOfferStatusRequest(BaseModel):
    status: str = Field(pattern="^(ACCEPTED|REJECTED|WITHDRAWN)$")


# ─────────────────────────────────────────────────────────────
# AI Matching
# ─────────────────────────────────────────────────────────────

class MatchResult(BaseModel):
    buyer_id: uuid.UUID
    buyer_org: str
    district: str
    offered_price: Optional[float]
    required_crop: str
    match_score: float
    reasons: list[str]
    rating: float
    is_verified: bool


class MatchResponse(BaseModel):
    listing_id: uuid.UUID
    matches: list[MatchResult]
    generated_at: datetime
    disclaimer: str = "AI-generated match scores are advisory only."


# ─────────────────────────────────────────────────────────────
# Storage Advisor
# ─────────────────────────────────────────────────────────────

class StorageAdviceRequest(BaseModel):
    crop_id: int
    mandi_id: int
    quantity_qtl: float = Field(gt=0)
    urgency: str = Field("MEDIUM", pattern="^(LOW|MEDIUM|HIGH)$")
    risk_tolerance: str = Field("MEDIUM", pattern="^(LOW|MEDIUM|HIGH)$")
    days_can_store: int = Field(90, ge=0, le=365)
    cost_per_day_per_qtl: float = Field(0.5, ge=0)


class StorageAdviceResponse(BaseModel):
    recommendation: str  # SELL | WAIT | STORE
    confidence: float
    current_price: float
    forecast_range_low: float
    forecast_range_high: float
    estimated_storage_cost: float
    expected_additional_return: float
    reasoning: list[str]
    risks: list[str]
    disclaimer: str = "AI recommendation is advisory. Final selling decision remains with the farmer."
    is_demo: bool


# ─────────────────────────────────────────────────────────────
# Quality Assessment
# ─────────────────────────────────────────────────────────────

class QualityAssessmentResponse(BaseModel):
    id: uuid.UUID
    crop_name: str
    grade: str
    confidence: float
    observations: list[str]
    recommended_action: str
    disclaimer: str
    is_demo: bool
    created_at: datetime


# ─────────────────────────────────────────────────────────────
# Income Analytics
# ─────────────────────────────────────────────────────────────

class IncomeSummaryResponse(BaseModel):
    total_revenue: float
    total_expenses: float
    net_income: float
    total_qty_sold: float
    average_selling_price: float
    crop_breakdown: list[dict[str, Any]]
    monthly_income: list[dict[str, Any]]
    top_crop: Optional[str]
    ai_insights: list[str]
    period_label: str


# ─────────────────────────────────────────────────────────────
# Chatbot
# ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: Optional[uuid.UUID] = None
    lang: str = Field("en", pattern="^(en|gu)$")


class ChatResponse(BaseModel):
    session_id: uuid.UUID
    message_id: uuid.UUID
    response: str
    agent_used: Optional[str]
    data: Optional[dict[str, Any]] = None
    is_demo: bool


# ─────────────────────────────────────────────────────────────
# Admin
# ─────────────────────────────────────────────────────────────

class AdminDashboardResponse(BaseModel):
    total_farmers: int
    total_buyers: int
    active_listings: int
    total_transactions: int
    total_market_value: float
    most_traded_crop: Optional[str]
    most_active_mandi: Optional[str]
    demo_mode: bool
