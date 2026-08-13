"""
AI Orchestrator / Supervisor Agent.
Routes user requests to the appropriate specialist agent, merges results,
and generates a unified, explainable response.

LLM calls go through get_llm_provider() which returns the active backend
(Groq, Granite, or rule-based fallback) — agents never import a concrete
provider directly.
"""
from datetime import datetime, timezone
from typing import Any

from app.services.llm.provider import get_llm_provider
from app.services.llm.prompt_manager import INTENT_CLASSIFICATION_PROMPT, get_chatbot_prompt
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ─────────────────────────────────────────────────────────────
# System prompt — injected as system role in every chat call
# ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = (
    "You are an AI agricultural market assistant for cotton and groundnut farmers in Gujarat, India. "
    "Your job is to help farmers understand market prices, compare mandis, find buyers, decide when "
    "to sell or store, and understand their income.\n\n"
    "You MUST follow these rules:\n"
    "1. Only use verified data provided to you — never invent prices, buyers, forecasts, or transactions.\n"
    "2. Clearly distinguish facts from predictions.\n"
    "3. Never guarantee profits or future prices.\n"
    "4. Communicate uncertainty honestly and show confidence levels.\n"
    "5. Use simple, farmer-friendly language — avoid technical jargon.\n"
    "6. Support both English and Gujarati based on the farmer's language.\n"
    "7. When you lack reliable data say: 'I don't have reliable data for this request.'\n"
    "8. Always end recommendations with: 'The final decision is yours.'\n"
    "9. Never fabricate buyer names, quantities, or contact information.\n"
    "10. Never claim AI crop grading is laboratory-certified."
)

# ─────────────────────────────────────────────────────────────
# Intent routing keywords
# ─────────────────────────────────────────────────────────────
INTENT_KEYWORDS: dict[str, list[str]] = {
    "price_query":    ["price", "rate", "bhav", "ભાવ", "mandi", "market", "cost", "today"],
    "sell_advice":    ["sell", "wait", "store", "should i", "advise", "timing", "hold", "vecho", "vechan"],
    "find_buyers":    ["buyer", "buy", "purchase", "offer", "match", "find", "kharidar"],
    "quality_check":  ["quality", "grade", "check image", "photo", "guna"],
    "income_query":   ["income", "revenue", "profit", "earning", "analytics", "summary", "aavak"],
    "forecast_query": ["forecast", "predict", "future", "trend", "bhavishya"],
}

# Canonical crop name map — LLMs may return lowercase or variant spellings
_CROP_CANONICAL: dict[str, str] = {
    "cotton": "Cotton",
    "kapas": "Cotton",
    "કપાસ": "Cotton",
    "groundnut": "Groundnut",
    "peanut": "Groundnut",
    "mungfali": "Groundnut",
    "મગફળી": "Groundnut",
}


def _normalise_crop(raw: str) -> str:
    """Return the canonical crop name (Title-case) regardless of input casing."""
    return _CROP_CANONICAL.get(raw.lower().strip(), raw.strip().title() if raw.strip() else "Cotton")


def _rule_based_intent(message: str) -> str:
    """Keyword-based intent classifier used when no LLM is available."""
    msg_lower = message.lower()
    scores: dict[str, int] = {
        intent: sum(1 for kw in keywords if kw in msg_lower)
        for intent, keywords in INTENT_KEYWORDS.items()
    }
    best = max(scores, key=lambda k: scores[k])
    if scores[best] == 0:
        return "general"
    # Tiebreak: more specific intents take precedence over price_query
    # e.g. "forecast" messages also contain "price" — forecast_query wins
    PRIORITY = ["forecast_query", "sell_advice", "find_buyers", "quality_check", "income_query", "price_query"]
    top_score = scores[best]
    for intent in PRIORITY:
        if scores.get(intent, 0) == top_score:
            return intent
    return best


class OrchestratorAgent:
    """
    Central AI Supervisor.
    1. Classify intent via LLM or keyword fallback.
    2. Delegate to the appropriate specialist agent(s).
    3. Run verified tools/calculations (Python — never LLM).
    4. Pass structured data to LLM for natural-language explanation.
    5. Return unified, explainable response.
    """

    # ── Intent classification ──────────────────────────────────

    async def classify_intent(self, message: str, lang: str = "en") -> dict[str, Any]:
        """
        Classify the user's intent.
        Uses LLM when available; falls back to keyword matching.
        Returns JSON with: intent, crop, quantity, location, language.
        """
        llm = get_llm_provider()
        if llm.available:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": INTENT_CLASSIFICATION_PROMPT.format(message=message)},
            ]
            result = await llm.chat_json(
                messages,
                fallback={"intent": _rule_based_intent(message), "crop": None, "language": lang},
            )
            # Validate the returned intent is one we recognise
            valid_intents = set(INTENT_KEYWORDS.keys()) | {"general"}
            if result.get("intent") not in valid_intents:
                result["intent"] = _rule_based_intent(message)
            return result

        return {
            "intent": _rule_based_intent(message),
            "crop": self._extract_crop(message),
            "quantity": None,
            "location": None,
            "language": lang,
        }

    def _extract_crop(self, message: str) -> str | None:
        msg = message.lower()
        if "cotton" in msg or "kapas" in msg or "કપાસ" in msg:
            return "Cotton"
        if "groundnut" in msg or "peanut" in msg or "mungfali" in msg or "મગફળી" in msg:
            return "Groundnut"
        return None

    # ── Main orchestration pipeline ────────────────────────────

    async def process(
        self,
        message: str,
        farmer_id: str | None = None,
        db=None,
        lang: str = "en",
        listing_id: str | None = None,
    ) -> dict[str, Any]:
        """
        Full agentic pipeline:
          message → intent → agent tool calls (Python/DB) → LLM explanation → response
        """
        intent_data = await self.classify_intent(message, lang)
        intent = intent_data.get("intent", "general")
        raw_crop = intent_data.get("crop") or self._extract_crop(message) or "Cotton"
        # Normalise crop name to Title-case so demo data lookups work correctly
        crop = _normalise_crop(raw_crop)
        location = intent_data.get("location")

        logger.info(
            "Orchestrator: intent=%s crop=%s provider=%s lang=%s",
            intent, crop, get_llm_provider().provider_name, lang,
        )

        result: dict[str, Any] = {
            "intent": intent,
            "crop": crop,
            "agents_used": [],
        }

        # ── Route to specialist agents (tool calls — no LLM fabrication) ──

        if intent in ("price_query", "forecast_query"):
            from app.agents.mandi_agent import MandiAgent
            mandi_result = await MandiAgent().run(
                crop=crop,
                district=location,
                include_forecast=(intent == "forecast_query"),
            )
            result.update(mandi_result)
            result["agents_used"].append("MandiAgent")

        elif intent == "sell_advice":
            from app.agents.mandi_agent import MandiAgent
            from app.agents.storage_agent import StorageAdvisorAgent
            mandi_data = await MandiAgent().run(crop=crop, include_forecast=True)
            advice = await StorageAdvisorAgent().advise(
                crop=crop,
                mandi_id=1,
                quantity_qtl=float(intent_data.get("quantity") or 50),
            )
            result.update(mandi_data)
            result["storage_advice"] = advice
            result["agents_used"] += ["MandiAgent", "StorageAdvisorAgent"]

        elif intent == "find_buyers":
            if db and listing_id:
                import uuid as uuid_mod
                from app.agents.buyer_matching_agent import BuyerMatchingAgent
                matches = await BuyerMatchingAgent().rank_buyers(
                    uuid_mod.UUID(listing_id), db
                )
                result.update(matches)
            else:
                result["message"] = "Please select a listing to find matching buyers."
            result["agents_used"].append("BuyerMatchingAgent")

        elif intent == "income_query":
            if db and farmer_id:
                import uuid as uuid_mod
                from app.agents.income_agent import IncomeAnalyticsAgent
                summary = await IncomeAnalyticsAgent().generate_income_summary(
                    uuid_mod.UUID(farmer_id), db
                )
                result.update(summary)
                result["agents_used"].append("IncomeAnalyticsAgent")
            else:
                result["message"] = "Please log in to view income analytics."

        else:
            result["agents_used"].append("ChatbotAssistant")

        # ── Generate natural language response via active LLM ──
        result["natural_response"] = await self._generate_response(message, result, lang)
        result["generated_at"] = datetime.now(timezone.utc).isoformat()
        result["disclaimer"] = (
            "AI predictions are advisory. Always verify with current market data. "
            "Final decisions remain with the farmer."
        )
        return result

    # ── Response generation ────────────────────────────────────

    async def _generate_response(
        self, original_message: str, data: dict[str, Any], lang: str
    ) -> str:
        """
        Build verified context from agent data, then ask the LLM to explain
        it in simple farmer-friendly language.
        The LLM receives only pre-computed numbers — it cannot invent them.
        """
        llm = get_llm_provider()

        # Build context from VERIFIED tool output (numbers come from Python/DB)
        context_lines: list[str] = []

        if data.get("current"):
            prices = data["current"].get("prices", [])
            if prices:
                p = prices[0]
                context_lines.append(
                    f"Current {p['crop_name']} price at {p['mandi_name']} mandi: "
                    f"Rs.{p['modal_price']}/quintal."
                    + (" [DEMO DATA]" if p.get("is_demo") else "")
                )

        if data.get("comparison"):
            best = data["comparison"].get("best_mandi")
            best_price = data["comparison"].get("best_modal_price")
            if best:
                context_lines.append(f"Best mandi today: {best} at Rs.{best_price}/quintal.")

        if data.get("storage_advice"):
            adv = data["storage_advice"]
            rec = adv.get("recommendation", "SELL")
            conf = adv.get("confidence", 0.0)
            reasoning = "; ".join(adv.get("reasoning", [])[:3])
            context_lines.append(
                f"Storage advice: {rec} (confidence {conf*100:.0f}%). Reason: {reasoning}."
            )

        if data.get("forecast"):
            fc = data["forecast"]
            context_lines.append(
                f"14-day price forecast: Rs.{fc.get('forecast_price_low')} – "
                f"Rs.{fc.get('forecast_price_high')} "
                f"(confidence {fc.get('confidence', 0)*100:.0f}%)."
            )

        if data.get("total_revenue") is not None:
            context_lines.append(
                f"Farmer total revenue: Rs.{data['total_revenue']}, "
                f"net income: Rs.{data['net_income']}."
            )

        context = "\n".join(context_lines) if context_lines else ""

        if llm.available:
            lang_instruction = (
                "Respond in Gujarati (gu)." if lang == "gu"
                else "Respond in English."
            )
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"The farmer asked: \"{original_message}\"\n\n"
                        f"Verified data from backend tools:\n{context or 'No specific data available.'}\n\n"
                        f"{lang_instruction} Use simple, farmer-friendly language. "
                        f"Do not invent any prices, names, or numbers beyond what is in the verified data above. "
                        f"End with: 'The final decision is yours.'"
                    ),
                },
            ]
            response = await llm.chat(messages, max_tokens=400)
            if response:
                return response

        # ── Rule-based fallback (when no LLM is available) ────
        return self._rule_based_response(data, lang)

    def _rule_based_response(self, data: dict[str, Any], lang: str) -> str:
        """Deterministic fallback used when no LLM is configured."""
        intent = data.get("intent", "general")
        crop = data.get("crop", "your crop")

        if intent == "price_query":
            prices = data.get("current", {}).get("prices", [])
            if prices:
                p = prices[0]
                demo_note = " (Demo data)" if p.get("is_demo") else ""
                return (
                    f"Current {p['crop_name']} price at {p['mandi_name']}: "
                    f"Rs.{p['modal_price']}/quintal.{demo_note}"
                )
            return f"Current prices for {crop} are not available right now."

        if intent == "sell_advice":
            adv = data.get("storage_advice", {})
            rec = adv.get("recommendation", "SELL")
            conf = adv.get("confidence", 0.0)
            reasons = " ".join(adv.get("reasoning", [])[:2])
            return (
                f"Recommendation: {rec} (Confidence: {conf*100:.0f}%). "
                f"{reasons} "
                f"The final decision is yours."
            )

        if intent == "forecast_query":
            fc = data.get("forecast", {})
            low = fc.get("forecast_price_low")
            high = fc.get("forecast_price_high")
            if low and high:
                return (
                    f"14-day price forecast for {crop}: "
                    f"Rs.{low} – Rs.{high}/quintal. "
                    f"This is an AI estimate — not a guaranteed market price."
                )

        if intent == "income_query":
            rev = data.get("total_revenue")
            if rev is not None:
                return (
                    f"Your total revenue is Rs.{rev:,.0f} and "
                    f"net income is Rs.{data.get('net_income', 0):,.0f}."
                )

        return (
            "I'm here to help with cotton and groundnut market intelligence. "
            "Ask me about prices, selling advice, buyer connections, or your income."
        )
