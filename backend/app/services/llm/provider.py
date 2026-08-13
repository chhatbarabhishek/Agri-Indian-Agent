"""
LLM provider factory.

Returns a BaseLLMProvider instance for whichever backend is configured via
LLM_PROVIDER environment variable.  Agents and the Orchestrator call
get_llm_provider() and never import a concrete provider directly.

Supported values for LLM_PROVIDER:
  groq      — Groq API (llama-3.3-70b-versatile by default)
  granite   — IBM watsonx.ai Granite
  auto      — try groq first, fall back to granite, then rule-based (default)

The key is NEVER logged or returned to callers.
"""
from app.services.llm.base import BaseLLMProvider
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Module-level singleton so providers are only initialised once per process
_provider: BaseLLMProvider | None = None


class _NullProvider(BaseLLMProvider):
    """
    Silent no-op provider used when no LLM backend is configured.
    Every call returns an empty string so agents fall back to rule-based logic.
    """
    @property
    def available(self) -> bool:
        return False

    @property
    def provider_name(self) -> str:
        return "none"

    async def generate(self, prompt, max_tokens=None, temperature=None) -> str:
        return ""

    async def chat(self, messages, max_tokens=None, temperature=None) -> str:
        return ""


def get_llm_provider() -> BaseLLMProvider:
    """
    Return the configured LLM provider singleton.
    Safe to call from anywhere in the backend — never exposes credentials.
    """
    global _provider
    if _provider is not None:
        return _provider

    from app.config.settings import get_settings
    settings = get_settings()
    requested = settings.LLM_PROVIDER.lower()

    if requested == "groq":
        _provider = _try_groq()
    elif requested == "granite":
        _provider = _try_granite()
    elif requested == "auto":
        # Prefer Groq if key is set; fall back to Granite; then null
        groq = _try_groq()
        if groq.available:
            _provider = groq
        else:
            granite = _try_granite()
            if granite.available:
                _provider = granite
            else:
                logger.warning(
                    "LLM_PROVIDER=auto: neither Groq nor Granite is configured. "
                    "AI assistant will use rule-based fallback responses."
                )
                _provider = _NullProvider()
    else:
        logger.warning(
            "Unknown LLM_PROVIDER=%r. Falling back to null provider.", requested
        )
        _provider = _NullProvider()

    if _provider.available:
        logger.info("LLM provider active: %s", _provider.provider_name)
    else:
        logger.info(
            "LLM provider not configured (%s). "
            "Platform will operate in rule-based mode.",
            _provider.provider_name,
        )

    return _provider


def reset_llm_provider() -> None:
    """Force re-initialisation on next call — used in tests only."""
    global _provider
    _provider = None


# ── Private helpers ────────────────────────────────────────────

def _try_groq() -> BaseLLMProvider:
    try:
        from app.services.llm.groq_provider import GroqProvider
        return GroqProvider()
    except Exception as exc:
        logger.warning("Failed to initialise Groq provider: %s", type(exc).__name__)
        return _NullProvider()


def _try_granite() -> BaseLLMProvider:
    try:
        from app.services.llm.granite_provider import GraniteProvider
        return GraniteProvider()
    except Exception as exc:
        logger.warning("Failed to initialise Granite provider: %s", type(exc).__name__)
        return _NullProvider()
