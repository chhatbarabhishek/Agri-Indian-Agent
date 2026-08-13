"""
Backend tests — auth, API, and agent unit tests.
Run: pytest tests/ -v --cov=app
"""
import pytest
from httpx import AsyncClient, ASGITransport

# ─────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────

@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


# ─────────────────────────────────────────────────────────────
# Health check
# ─────────────────────────────────────────────────────────────

@pytest.mark.anyio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


# ─────────────────────────────────────────────────────────────
# Auth tests
# ─────────────────────────────────────────────────────────────

@pytest.mark.anyio
async def test_register_invalid_role(client):
    response = await client.post("/api/v1/auth/register", json={
        "email": "test@test.com",
        "password": "Test@1234",
        "role": "INVALID",
        "full_name": "Test User",
        "district": "Rajkot",
    })
    assert response.status_code == 422  # Pydantic validation error


@pytest.mark.anyio
async def test_register_short_password(client):
    response = await client.post("/api/v1/auth/register", json={
        "email": "test@test.com",
        "password": "short",
        "role": "FARMER",
        "full_name": "Test User",
        "district": "Rajkot",
    })
    assert response.status_code == 422


@pytest.mark.anyio
async def test_login_wrong_credentials(client):
    response = await client.post("/api/v1/auth/login", json={
        "email": "nonexistent@test.com",
        "password": "wrongpassword",
    })
    assert response.status_code == 401


# ─────────────────────────────────────────────────────────────
# Forecasting unit tests (no DB needed)
# ─────────────────────────────────────────────────────────────

def test_forecast_with_sufficient_data():
    from app.services.forecasting.exp_smoothing import forecast_price
    prices = [7000 + i * 10 + (i % 3) * 50 for i in range(90)]
    result = forecast_price(prices, horizon_days=14)
    assert "forecast_price_low" in result
    assert "forecast_price_high" in result
    assert 0 < result["confidence"] <= 1.0
    assert result["forecast_price_low"] < result["forecast_price_high"]


def test_forecast_insufficient_data():
    from app.services.forecasting.exp_smoothing import forecast_price
    result = forecast_price([7200.0], horizon_days=14)
    assert result["confidence"] == 0.40
    assert result["model_used"] == "insufficient_data_baseline"


def test_forecast_stable_market():
    from app.services.forecasting.exp_smoothing import forecast_price
    prices = [7200.0] * 60
    result = forecast_price(prices, horizon_days=14)
    assert result["confidence"] > 0.5


# ─────────────────────────────────────────────────────────────
# Demo market data provider tests
# ─────────────────────────────────────────────────────────────

@pytest.mark.anyio
async def test_demo_provider_returns_data():
    from app.services.market_data.demo import DemoMarketDataProvider
    provider = DemoMarketDataProvider()
    assert provider.is_demo is True
    prices = await provider.get_current_prices(crop_name="Cotton")
    assert len(prices) > 0
    assert all(p["is_demo"] for p in prices)


@pytest.mark.anyio
async def test_demo_provider_historical():
    from app.services.market_data.demo import DemoMarketDataProvider
    provider = DemoMarketDataProvider()
    history = await provider.get_historical_prices("Groundnut", mandi_id=1, days=30)
    assert len(history) == 30
    assert all("modal_price" in h for h in history)


@pytest.mark.anyio
async def test_demo_compare_mandis():
    from app.services.market_data.demo import DemoMarketDataProvider
    provider = DemoMarketDataProvider()
    comparison = await provider.compare_mandis("Cotton")
    # Should be sorted descending by modal_price
    prices = [m["modal_price"] for m in comparison]
    assert prices == sorted(prices, reverse=True)


# ─────────────────────────────────────────────────────────────
# Storage advisor rule-based logic
# ─────────────────────────────────────────────────────────────

@pytest.mark.anyio
async def test_storage_advisor_high_urgency():
    from app.agents.storage_agent import StorageAdvisorAgent
    agent = StorageAdvisorAgent()
    result = await agent.advise(
        crop="Cotton", mandi_id=1, quantity_qtl=50,
        urgency="HIGH", risk_tolerance="MEDIUM"
    )
    assert result["recommendation"] == "SELL"
    assert 0 < result["confidence"] <= 1.0
    assert result["disclaimer"]


@pytest.mark.anyio
async def test_storage_advisor_output_schema():
    from app.agents.storage_agent import StorageAdvisorAgent
    agent = StorageAdvisorAgent()
    result = await agent.advise("Groundnut", mandi_id=1, quantity_qtl=30)
    required = ["recommendation", "confidence", "current_price", "reasoning", "risks", "disclaimer"]
    for key in required:
        assert key in result, f"Missing key: {key}"


# ─────────────────────────────────────────────────────────────
# Security: JWT decode
# ─────────────────────────────────────────────────────────────

def test_jwt_create_and_decode():
    from app.utils.security import create_access_token, decode_token
    token = create_access_token("test-user-id")
    payload = decode_token(token)
    assert payload["sub"] == "test-user-id"
    assert payload["type"] == "access"


def test_jwt_invalid_raises():
    from jose import JWTError
    from app.utils.security import decode_token
    with pytest.raises(JWTError):
        decode_token("not.a.valid.token")


def test_password_hash_verify():
    from app.utils.security import hash_password, verify_password
    hashed = hash_password("SecurePass123")
    assert verify_password("SecurePass123", hashed)
    assert not verify_password("WrongPass", hashed)


# ─────────────────────────────────────────────────────────────
# AI Safety: demo labels must be present
# ─────────────────────────────────────────────────────────────

@pytest.mark.anyio
async def test_demo_prices_have_demo_label():
    from app.services.market_data.demo import DemoMarketDataProvider
    p = DemoMarketDataProvider()
    prices = await p.get_current_prices()
    for price in prices:
        assert price["is_demo"] is True, "Demo prices must always set is_demo=True"


def test_quality_assessment_has_disclaimer():
    from app.agents.quality_agent import DISCLAIMER
    assert "official" in DISCLAIMER.lower() or "not" in DISCLAIMER.lower()


def test_storage_recommendation_has_disclaimer():
    from app.agents.storage_agent import DISCLAIMER
    assert "farmer" in DISCLAIMER.lower()
