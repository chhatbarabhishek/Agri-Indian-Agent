"""
Groq LLM provider.

Uses Groq's OpenAI-compatible REST API via the `openai` Python SDK.
All credentials come exclusively from environment variables.
The API key is NEVER logged, returned in responses, or exposed to the frontend.

Safe log messages only:
  - "Groq client initialised (model=llama-3.3-70b-versatile)"
  - "Groq request completed in 1.4s"
  - "Groq unavailable — falling back to rule-based logic"
"""
import time
from typing import Any

from app.services.llm.base import BaseLLMProvider
from app.utils.logger import get_logger

logger = get_logger(__name__)

_GROQ_BASE_URL = "https://api.groq.com/openai/v1"


class GroqProvider(BaseLLMProvider):
    """
    Groq LLM backend via OpenAI-compatible endpoint.
    Requires: GROQ_API_KEY, GROQ_MODEL in environment / settings.
    """

    def __init__(self) -> None:
        from app.config.settings import get_settings
        self._settings = get_settings()
        self._client = None
        self._ready = False
        self._model = self._settings.GROQ_MODEL
        self._max_tokens = 1024
        self._temperature = 0.2
        self._init_client()

    def _init_client(self) -> None:
        api_key = self._settings.GROQ_API_KEY
        if not api_key:
            logger.warning("Groq AI integration: not configured (GROQ_API_KEY missing).")
            return
        try:
            from openai import AsyncOpenAI  # openai>=1.0 ships with async support
            self._client = AsyncOpenAI(
                api_key=api_key,           # kept server-side; never logged or returned
                base_url=_GROQ_BASE_URL,
            )
            self._ready = True
            # Safe log — model name only, NOT the key
            logger.info("Groq AI integration: configured (model=%s)", self._model)
        except ImportError:
            logger.error(
                "openai package not installed. Run: pip install openai>=1.0"
            )
        except Exception as exc:
            logger.error("Groq client init failed: %s", exc)

    # ── BaseLLMProvider interface ──────────────────────────────

    @property
    def available(self) -> bool:
        return self._ready and self._client is not None

    @property
    def provider_name(self) -> str:
        return "groq"

    async def generate(
        self,
        prompt: str,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """Single-turn completion via chat API (Groq only supports chat endpoint)."""
        return await self.chat(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
        )

    async def chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """
        Chat completion.  Returns empty string on any error so callers
        can fall back gracefully without crashing the platform.
        """
        if not self.available:
            logger.debug("Groq unavailable — caller will use rule-based fallback.")
            return ""

        t0 = time.monotonic()
        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                max_tokens=max_tokens or self._max_tokens,
                temperature=temperature if temperature is not None else self._temperature,
            )
            elapsed = time.monotonic() - t0
            text = response.choices[0].message.content or ""
            logger.info(
                "Groq request completed (model=%s, tokens=%s, latency=%.2fs)",
                self._model,
                response.usage.total_tokens if response.usage else "?",
                elapsed,
            )
            return text.strip()

        except Exception as exc:
            elapsed = time.monotonic() - t0
            err_type = type(exc).__name__
            # Safe error log — exception type only, no credentials
            if "AuthenticationError" in err_type or "401" in str(exc):
                logger.error(
                    "Groq authentication failed after %.2fs. "
                    "Check GROQ_API_KEY in server configuration.", elapsed
                )
            elif "RateLimitError" in err_type or "429" in str(exc):
                logger.warning("Groq rate limit reached after %.2fs.", elapsed)
            elif "Timeout" in err_type or "timeout" in str(exc).lower():
                logger.warning("Groq request timed out after %.2fs.", elapsed)
            else:
                logger.error("Groq request error after %.2fs: %s", elapsed, err_type)
            return ""
