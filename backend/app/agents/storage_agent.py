"""
Storage & Selling Timing Advisor Agent.
Recommends SELL / WAIT / STORE based on price trends, forecast, storage costs.
"""
from datetime import datetime, timezone
from typing import Any

from app.services.forecasting.exp_smoothing import forecast_price
from app.services.market_data.factory import get_market_data_provider
from app.utils.logger import get_logger

logger = get_logger(__name__)

DISCLAIMER = (
    "AI-generated recommendation. Market prices can change unexpectedly. "
    "Final selling decision remains with the farmer."
)


class StorageAdvisorAgent:
    """
    Agent 3 — Storage & Selling Timing.
    Tools: get_market_trend, calculate_storage_cost, estimate_future_price, calculate_expected_return
    """

    def __init__(self) -> None:
        self.provider = get_market_data_provider()

    # ── Tools ──────────────────────────────────────────────────

    async def get_market_trend(self, crop: str, mandi_id: int, days: int = 30) -> dict[str, Any]:
        history = await self.provider.get_historical_prices(crop, mandi_id, days)
        prices = [h["modal_price"] for h in history]
        if len(prices) < 2:
            return {"trend": "UNKNOWN", "slope": 0.0, "avg": 0.0, "prices": []}
        from app.services.forecasting.exp_smoothing import _trend_slope
        slope = _trend_slope(prices)
        avg = sum(prices) / len(prices)
        trend = "UP" if slope > 10 else ("DOWN" if slope < -10 else "STABLE")
        return {"trend": trend, "slope": round(slope, 2), "avg": round(avg, 2), "prices": prices}

    def calculate_storage_cost(
        self,
        quantity_qtl: float,
        days_can_store: int,
        cost_per_day_per_qtl: float = 0.50,
    ) -> float:
        """Estimated storage cost in ₹."""
        return round(quantity_qtl * days_can_store * cost_per_day_per_qtl, 2)

    async def estimate_future_price(
        self, crop: str, mandi_id: int, horizon_days: int
    ) -> dict[str, Any]:
        history = await self.provider.get_historical_prices(crop, mandi_id, days=90)
        prices = [h["modal_price"] for h in history]
        return forecast_price(prices, horizon_days)

    def calculate_expected_return(
        self,
        current_price: float,
        forecast_low: float,
        forecast_high: float,
        quantity_qtl: float,
        storage_cost: float,
    ) -> dict[str, Any]:
        forecast_mid = (forecast_low + forecast_high) / 2
        price_diff = forecast_mid - current_price
        gross_gain = price_diff * quantity_qtl
        net_gain = gross_gain - storage_cost
        return {
            "current_revenue": round(current_price * quantity_qtl, 2),
            "expected_future_revenue": round(forecast_mid * quantity_qtl, 2),
            "storage_cost": storage_cost,
            "expected_net_gain": round(net_gain, 2),
        }

    # ── Main reasoning ─────────────────────────────────────────

    async def advise(
        self,
        crop: str,
        mandi_id: int,
        quantity_qtl: float,
        urgency: str = "MEDIUM",
        risk_tolerance: str = "MEDIUM",
        days_can_store: int = 90,
        cost_per_day_per_qtl: float = 0.50,
    ) -> dict[str, Any]:
        trend_data = await self.get_market_trend(crop, mandi_id, days=30)
        current_prices = await self.provider.get_current_prices(crop_name=crop, mandi_id=mandi_id)
        current_price = current_prices[0]["modal_price"] if current_prices else trend_data["avg"]

        forecast_data = await self.estimate_future_price(crop, mandi_id, days_can_store // 2)
        storage_cost = self.calculate_storage_cost(quantity_qtl, days_can_store, cost_per_day_per_qtl)
        return_data = self.calculate_expected_return(
            current_price,
            forecast_data["forecast_price_low"],
            forecast_data["forecast_price_high"],
            quantity_qtl,
            storage_cost,
        )

        # ── Rule-based decision logic ──────────────────────────
        recommendation, reasoning, risks, confidence = self._decide(
            current_price=current_price,
            avg_30d=trend_data["avg"],
            trend=trend_data["trend"],
            forecast_low=forecast_data["forecast_price_low"],
            forecast_high=forecast_data["forecast_price_high"],
            forecast_confidence=float(forecast_data["confidence"]),
            net_gain=return_data["expected_net_gain"],
            urgency=urgency,
            risk_tolerance=risk_tolerance,
            days_can_store=days_can_store,
        )

        # Try to enhance reasoning with the active LLM provider (Groq / Granite / none)
        try:
            from app.services.llm.provider import get_llm_provider
            from app.services.llm.prompt_manager import SELL_ADVICE_PROMPT
            from app.agents.orchestrator import SYSTEM_PROMPT
            llm = get_llm_provider()
            if llm.available:
                user_content = SELL_ADVICE_PROMPT.format(
                    crop=crop,
                    current_price=current_price,
                    avg_30d=trend_data["avg"],
                    trend=trend_data["trend"],
                    forecast_low=forecast_data["forecast_price_low"],
                    forecast_high=forecast_data["forecast_price_high"],
                    confidence=round(forecast_data["confidence"] * 100, 0),
                    storage_cost=storage_cost,
                    storage_days=days_can_store,
                    urgency=urgency,
                    risk_tolerance=risk_tolerance,
                )
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ]
                llm_result = await llm.chat_json(
                    messages,
                    fallback={
                        "recommendation": recommendation,
                        "confidence": confidence,
                        "reasoning": reasoning,
                        "risks": risks,
                    },
                )
                if llm_result.get("recommendation") in ("SELL", "WAIT", "STORE"):
                    recommendation = llm_result["recommendation"]
                    confidence = float(llm_result.get("confidence", confidence))
                    reasoning = llm_result.get("reasoning", reasoning)
                    risks = llm_result.get("risks", risks)
        except Exception as exc:
            logger.warning("LLM reasoning failed for StorageAdvisor: %s", type(exc).__name__)

        return {
            "agent": "StorageAdvisorAgent",
            "recommendation": recommendation,
            "confidence": round(confidence, 4),
            "current_price": current_price,
            "avg_30d_price": trend_data["avg"],
            "trend": trend_data["trend"],
            "forecast_price_low": forecast_data["forecast_price_low"],
            "forecast_price_high": forecast_data["forecast_price_high"],
            "forecast_confidence": forecast_data["confidence"],
            "estimated_storage_cost": storage_cost,
            "expected_additional_return": return_data["expected_net_gain"],
            "reasoning": reasoning,
            "risks": risks,
            "disclaimer": DISCLAIMER,
            "is_demo": self.provider.is_demo,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    def _decide(
        self,
        current_price: float,
        avg_30d: float,
        trend: str,
        forecast_low: float,
        forecast_high: float,
        forecast_confidence: float,
        net_gain: float,
        urgency: str,
        risk_tolerance: str,
        days_can_store: int,
    ) -> tuple[str, list[str], list[str], float]:
        reasoning: list[str] = []
        risks: list[str] = []

        # Urgency override
        if urgency == "HIGH":
            reasoning.append("Farmer urgency is HIGH — immediate liquidity may be needed.")
            risks.append("Waiting may not be feasible given urgency.")
            return "SELL", reasoning, risks, 0.80

        if days_can_store < 7:
            return "SELL", ["Storage capacity is limited."], ["Cannot wait — insufficient storage."], 0.85

        price_ratio = current_price / avg_30d if avg_30d else 1.0

        if trend == "UP" and net_gain > 200 and risk_tolerance in ("MEDIUM", "HIGH"):
            reasoning.append(f"Price trend is upward — expected to rise.")
            reasoning.append(f"Net gain from waiting ~₹{net_gain:.0f}")
            if forecast_confidence > 0.65:
                reasoning.append(f"Forecast confidence is {forecast_confidence * 100:.0f}% — moderate reliability.")
            risks.append("Market prices can decline unexpectedly.")
            risks.append("Storage costs reduce actual gain over time.")
            return "WAIT", reasoning, risks, 0.70

        if trend == "DOWN" or price_ratio >= 1.05:
            reasoning.append("Current price is at or above 30-day average — favourable time to sell.")
            reasoning.append("Downward trend detected — waiting may result in lower prices.")
            risks.append("Prices might recover after a short dip.")
            return "SELL", reasoning, risks, 0.78

        if days_can_store >= 30 and net_gain > 0:
            reasoning.append("Current price is below 30-day average — potential upside exists.")
            reasoning.append(f"Estimated net gain from storage: ₹{net_gain:.0f}")
            risks.append("Price forecast uncertainty is moderate.")
            risks.append("Storage costs accumulate daily.")
            return "STORE", reasoning, risks, 0.65

        reasoning.append("Market conditions are neutral — moderate price stability.")
        reasoning.append("No strong signal to wait or sell immediately.")
        risks.append("Market outlook is uncertain.")
        return "SELL", reasoning, risks, 0.60
