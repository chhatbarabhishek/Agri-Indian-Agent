"""
Farmer Income & Market Analytics Agent.
Computes revenue, profit, crop breakdowns, monthly trends, and AI insights.
"""
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import IncomeRecord, IncomeType, Transaction
from app.utils.logger import get_logger

logger = get_logger(__name__)


class IncomeAnalyticsAgent:
    """
    Agent 5 — Farmer Income Analytics.
    Tools: get_transactions, calculate_revenue, calculate_profit, generate_income_summary, generate_ai_insights
    """

    async def get_transactions(
        self,
        farmer_id: uuid.UUID,
        db: AsyncSession,
        year: int | None = None,
    ) -> list[Transaction]:
        q = select(Transaction).where(Transaction.farmer_id == farmer_id)
        if year:
            q = q.where(
                Transaction.completed_at >= datetime(year, 1, 1, tzinfo=timezone.utc),
                Transaction.completed_at < datetime(year + 1, 1, 1, tzinfo=timezone.utc),
            )
        result = await db.execute(q)
        return result.scalars().all()

    async def get_income_records(
        self, farmer_id: uuid.UUID, db: AsyncSession
    ) -> list[IncomeRecord]:
        result = await db.execute(
            select(IncomeRecord).where(IncomeRecord.farmer_id == farmer_id)
        )
        return result.scalars().all()

    def calculate_revenue(self, transactions: list[Transaction]) -> float:
        return sum(float(t.total_value) for t in transactions if t.status.value == "COMPLETED")

    def calculate_profit(self, revenue: float, expenses: float) -> float:
        return revenue - expenses

    async def generate_income_summary(
        self,
        farmer_id: uuid.UUID,
        db: AsyncSession,
        period_label: str = "This Season",
    ) -> dict[str, Any]:
        transactions = await self.get_transactions(farmer_id, db)
        income_records = await self.get_income_records(farmer_id, db)

        # Revenue from completed transactions
        total_revenue = sum(
            float(t.total_value) for t in transactions if t.status.value == "COMPLETED"
        )
        total_qty = sum(
            float(t.quantity) for t in transactions if t.status.value == "COMPLETED"
        )
        avg_price = (total_revenue / total_qty) if total_qty > 0 else 0.0

        # Expenses from income records
        total_expenses = sum(
            float(r.amount) for r in income_records if r.type == IncomeType.EXPENSE
        )

        net_income = total_revenue - total_expenses

        # Crop-wise breakdown
        crop_revenue: dict[str, float] = defaultdict(float)
        crop_qty: dict[str, float] = defaultdict(float)
        for r in income_records:
            if r.type == IncomeType.SALE and r.crop_name:
                crop_revenue[r.crop_name] += float(r.amount)
                crop_qty[r.crop_name] += 1  # simplified count

        crop_breakdown = [
            {"crop": crop, "revenue": round(rev, 2), "pct": round(rev / total_revenue * 100, 1) if total_revenue else 0}
            for crop, rev in sorted(crop_revenue.items(), key=lambda x: x[1], reverse=True)
        ]

        top_crop = crop_breakdown[0]["crop"] if crop_breakdown else None

        # Monthly income trend
        monthly: dict[str, float] = defaultdict(float)
        for r in income_records:
            if r.type == IncomeType.SALE:
                month_key = r.recorded_at.strftime("%Y-%m")
                monthly[month_key] += float(r.amount)
        monthly_income = [
            {"month": k, "amount": round(v, 2)}
            for k, v in sorted(monthly.items())
        ]

        # AI insights
        insights = await self.generate_ai_insights(
            total_revenue=total_revenue,
            net_income=net_income,
            top_crop=top_crop,
            crop_breakdown=crop_breakdown,
            avg_price=avg_price,
        )

        return {
            "agent": "IncomeAnalyticsAgent",
            "total_revenue": round(total_revenue, 2),
            "total_expenses": round(total_expenses, 2),
            "net_income": round(net_income, 2),
            "total_qty_sold": round(total_qty, 2),
            "average_selling_price": round(avg_price, 2),
            "crop_breakdown": crop_breakdown,
            "monthly_income": monthly_income,
            "top_crop": top_crop,
            "ai_insights": insights,
            "period_label": period_label,
        }

    async def generate_ai_insights(
        self,
        total_revenue: float,
        net_income: float,
        top_crop: str | None,
        crop_breakdown: list[dict],
        avg_price: float,
    ) -> list[str]:
        """Generate AI-powered insights. Uses active LLM provider (Groq/Granite) or rule-based fallback."""
        try:
            from app.services.llm.provider import get_llm_provider
            from app.services.llm.prompt_manager import INCOME_INSIGHT_PROMPT
            from app.agents.orchestrator import SYSTEM_PROMPT
            llm = get_llm_provider()
            if llm.available:
                crop_str = ", ".join(f"{c['crop']}: {c['pct']}%" for c in crop_breakdown)
                user_content = INCOME_INSIGHT_PROMPT.format(
                    total_revenue=total_revenue,
                    net_income=net_income,
                    top_crop=top_crop or "N/A",
                    price_comparison="data not available",
                    crop_breakdown=crop_str,
                )
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ]
                result = await llm.chat_json(messages, fallback={})
                if result.get("insights"):
                    return result["insights"]
        except Exception as exc:
            logger.warning("LLM income insights failed: %s", type(exc).__name__)

        # Rule-based fallback insights
        insights: list[str] = []
        if total_revenue > 0:
            insights.append(f"Total season revenue: ₹{total_revenue:,.0f}.")
        if top_crop:
            pct = next((c["pct"] for c in crop_breakdown if c["crop"] == top_crop), 0)
            insights.append(f"{top_crop} contributed {pct}% of your total agricultural revenue.")
        if net_income > 0:
            margin = (net_income / total_revenue * 100) if total_revenue else 0
            insights.append(f"Net income margin is {margin:.1f}%. Compare prices from nearby mandis before your next sale.")
        if not insights:
            insights.append("Record your transactions to see personalized income insights.")
        return insights
