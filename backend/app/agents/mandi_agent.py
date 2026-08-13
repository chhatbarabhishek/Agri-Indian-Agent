"""
Mandi Price Intelligence & Forecasting Agent.
Provides current prices, historical trends, mandi comparison, and price forecasts.
"""
import time
from datetime import datetime, timezone
from typing import Any

from app.services.forecasting.exp_smoothing import forecast_price
from app.services.market_data.factory import get_market_data_provider
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MandiAgent:
    """
    Agent 1 — Market Intelligence.
    Tools: get_current_price, get_historical_prices, compare_mandis, forecast_price
    """

    def __init__(self) -> None:
        self.provider = get_market_data_provider()

    # ── Tools ──────────────────────────────────────────────────

    async def get_current_price(
        self,
        crop: str,
        mandi_id: int | None = None,
        district: str | None = None,
    ) -> dict[str, Any]:
        t0 = time.monotonic()
        prices = await self.provider.get_current_prices(
            crop_name=crop, mandi_id=mandi_id, district=district
        )
        logger.debug("MandiAgent.get_current_price took %.2fs", time.monotonic() - t0)
        return {"prices": prices, "is_demo": self.provider.is_demo}

    async def get_historical_prices(
        self, crop: str, mandi_id: int, days: int = 90
    ) -> dict[str, Any]:
        history = await self.provider.get_historical_prices(crop, mandi_id, days)
        return {"history": history, "is_demo": self.provider.is_demo}

    async def compare_mandis(
        self, crop: str, district: str | None = None
    ) -> dict[str, Any]:
        comparison = await self.provider.compare_mandis(crop, district)
        best = comparison[0] if comparison else {}
        return {
            "mandis": comparison,
            "best_mandi": best.get("mandi_name"),
            "best_modal_price": best.get("modal_price"),
            "is_demo": self.provider.is_demo,
        }

    async def forecast_price_tool(
        self, crop: str, mandi_id: int, horizon_days: int = 14
    ) -> dict[str, Any]:
        history = await self.provider.get_historical_prices(crop, mandi_id, days=90)
        prices = [h["modal_price"] for h in history]
        result = forecast_price(prices, horizon_days)
        return {**result, "is_demo": self.provider.is_demo}

    # ── Orchestrated entry point ───────────────────────────────

    async def run(
        self,
        crop: str,
        mandi_id: int | None = None,
        district: str | None = None,
        include_forecast: bool = True,
        horizon_days: int = 14,
    ) -> dict[str, Any]:
        """Full analysis: current price + comparison + optional forecast."""
        current = await self.get_current_price(crop, mandi_id, district)
        comparison = await self.compare_mandis(crop, district)

        forecast: dict[str, Any] = {}
        if include_forecast and mandi_id:
            forecast = await self.forecast_price_tool(crop, mandi_id, horizon_days)
        elif include_forecast and comparison.get("mandis"):
            top_mandi_id = comparison["mandis"][0].get("mandi_id", 1)
            forecast = await self.forecast_price_tool(crop, top_mandi_id, horizon_days)

        return {
            "agent": "MandiAgent",
            "crop": crop,
            "current": current,
            "comparison": comparison,
            "forecast": forecast,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "is_demo": self.provider.is_demo,
            "demo_notice": (
                "⚠️ DEMO MODE — Market data shown is simulated for demonstration purposes."
                if self.provider.is_demo else None
            ),
        }
