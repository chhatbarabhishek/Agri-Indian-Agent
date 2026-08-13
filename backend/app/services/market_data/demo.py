"""
DemoMarketDataProvider — generates realistic but clearly labelled demo data for
Gujarat cotton and groundnut mandis. Used when MARKET_DATA_PROVIDER=demo or when
live APIs are unavailable.

IMPORTANT: This data is SIMULATED. It must never be presented as real market data.
"""
import random
from datetime import datetime, timedelta, timezone
from typing import Any

from app.services.market_data.base import MarketDataProvider

# ─────────────────────────────────────────────────────────────
# Static reference data for Gujarat mandis
# ─────────────────────────────────────────────────────────────

GUJARAT_MANDIS: list[dict[str, Any]] = [
    {"id": 1, "name": "Rajkot",     "district": "Rajkot"},
    {"id": 2, "name": "Gondal",     "district": "Rajkot"},
    {"id": 3, "name": "Morbi",      "district": "Morbi"},
    {"id": 4, "name": "Amreli",     "district": "Amreli"},
    {"id": 5, "name": "Bhavnagar",  "district": "Bhavnagar"},
    {"id": 6, "name": "Junagadh",   "district": "Junagadh"},
    {"id": 7, "name": "Jamnagar",   "district": "Jamnagar"},
    {"id": 8, "name": "Surendranagar","district": "Surendranagar"},
    {"id": 9, "name": "Botad",      "district": "Botad"},
    {"id": 10,"name": "Porbandar",  "district": "Porbandar"},
]

# Base modal prices (₹/quintal) — realistic Gujarat ranges
BASE_PRICES: dict[str, dict[str, float]] = {
    "Cotton": {
        "modal": 7200.0, "spread": 300.0,
        "min_base": 6800.0, "max_base": 7800.0,
    },
    "Groundnut": {
        "modal": 5800.0, "spread": 250.0,
        "min_base": 5400.0, "max_base": 6400.0,
    },
}

CROP_VARIETIES: dict[str, list[str]] = {
    "Cotton": ["Bt Cotton", "Shankar-6", "DCH-32"],
    "Groundnut": ["Bold", "Java", "TG-37A", "GG-20"],
}


def _seed_for_date(mandi_id: int, crop: str, date: datetime) -> int:
    """Deterministic seed so the same date always returns the same price."""
    return hash(f"{mandi_id}-{crop}-{date.date()}") & 0x7FFFFFFF


def _generate_price(base: dict, mandi_id: int, crop: str, date: datetime) -> dict[str, float]:
    rng = random.Random(_seed_for_date(mandi_id, crop, date))
    # Seasonal drift: prices slightly higher in Nov-Jan
    seasonal = 200 if date.month in (11, 12, 1) else 0
    trend_days = (date - datetime(date.year, 4, 1, tzinfo=timezone.utc)).days
    trend = min(trend_days * 2, 400)

    modal = base["modal"] + seasonal + trend + rng.uniform(-base["spread"], base["spread"])
    min_p = modal - rng.uniform(50, 200)
    max_p = modal + rng.uniform(50, 300)
    return {
        "min_price": round(min_p, 2),
        "max_price": round(max_p, 2),
        "modal_price": round(modal, 2),
    }


class DemoMarketDataProvider(MarketDataProvider):
    """Simulated Gujarat mandi price data — clearly labelled as DEMO."""

    @property
    def is_demo(self) -> bool:
        return True

    async def get_current_prices(
        self,
        crop_name: str | None = None,
        mandi_id: int | None = None,
        district: str | None = None,
    ) -> list[dict]:
        today = datetime.now(timezone.utc)
        results: list[dict] = []

        crops_to_show = [crop_name] if crop_name else list(BASE_PRICES.keys())
        mandis_to_show = [m for m in GUJARAT_MANDIS if mandi_id is None or m["id"] == mandi_id]
        if district:
            mandis_to_show = [m for m in mandis_to_show if m["district"].lower() == district.lower()]

        for mandi in mandis_to_show:
            for crop in crops_to_show:
                if crop not in BASE_PRICES:
                    continue
                prices = _generate_price(BASE_PRICES[crop], mandi["id"], crop, today)
                variety = CROP_VARIETIES[crop][0]
                results.append({
                    "mandi_id": mandi["id"],
                    "mandi_name": mandi["name"],
                    "district": mandi["district"],
                    "crop_name": crop,
                    "variety": variety,
                    **prices,
                    "price_date": today.isoformat(),
                    "is_demo": True,
                    "source": "DEMO — Simulated data for demonstration purposes",
                })
        return results

    async def get_historical_prices(
        self,
        crop_name: str,
        mandi_id: int,
        days: int = 90,
    ) -> list[dict]:
        if crop_name not in BASE_PRICES:
            return []
        today = datetime.now(timezone.utc)
        history: list[dict] = []
        for d in range(days - 1, -1, -1):
            date = today - timedelta(days=d)
            prices = _generate_price(BASE_PRICES[crop_name], mandi_id, crop_name, date)
            history.append({
                "date": date.date().isoformat(),
                "modal_price": prices["modal_price"],
                "min_price": prices["min_price"],
                "max_price": prices["max_price"],
                "is_demo": True,
            })
        return history

    async def compare_mandis(
        self,
        crop_name: str,
        district: str | None = None,
    ) -> list[dict]:
        if crop_name not in BASE_PRICES:
            return []
        today = datetime.now(timezone.utc)
        mandis = GUJARAT_MANDIS
        if district:
            mandis = [m for m in mandis if m["district"].lower() == district.lower()]

        results: list[dict] = []
        for mandi in mandis:
            prices = _generate_price(BASE_PRICES[crop_name], mandi["id"], crop_name, today)
            results.append({
                "mandi_id": mandi["id"],
                "mandi_name": mandi["name"],
                "district": mandi["district"],
                "modal_price": prices["modal_price"],
                "min_price": prices["min_price"],
                "max_price": prices["max_price"],
                "is_demo": True,
            })
        # Sort best modal price first
        results.sort(key=lambda x: x["modal_price"], reverse=True)
        return results
