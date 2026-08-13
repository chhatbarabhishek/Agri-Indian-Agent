"""
IBM Granite LLM client.
All IBM watsonx.ai calls are routed through this single module.
Credentials are loaded exclusively from environment variables.

If credentials are not configured, the client returns fallback rule-based responses
so the application continues to work in Demo Mode without Granite access.
"""
import json
from typing import Any

from app.config.settings import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


class GraniteClient:
    """Thin wrapper around the IBM watsonx.ai Python SDK."""

    def __init__(self) -> None:
        self._client = None
        self._available = False
        if settings.granite_available:
            self._init_client()

    def _init_client(self) -> None:
        try:
            from ibm_watsonx_ai import APIClient, Credentials  # type: ignore
            creds = Credentials(url=settings.IBM_WATSONX_URL, api_key=settings.IBM_WATSONX_APIKEY)
            self._client = APIClient(creds)
            self._available = True
            logger.info("IBM Granite client initialised (model=%s)", settings.IBM_GRANITE_MODEL_ID)
        except Exception as exc:
            logger.warning("IBM Granite client init failed: %s. Falling back to rule-based responses.", exc)
            self._available = False

    @property
    def available(self) -> bool:
        return self._available

    async def generate(
        self,
        prompt: str,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """
        Generate text from IBM Granite.
        Falls back to an empty string on failure; callers must handle gracefully.
        """
        if not self._available or self._client is None:
            logger.debug("Granite unavailable — caller will use rule-based fallback.")
            return ""

        try:
            from ibm_watsonx_ai.foundation_models import ModelInference  # type: ignore
            model = ModelInference(
                model_id=settings.IBM_GRANITE_MODEL_ID,
                api_client=self._client,
                project_id=settings.IBM_WATSONX_PROJECT_ID,
                params={
                    "max_new_tokens": max_tokens or settings.IBM_GRANITE_MAX_TOKENS,
                    "temperature": temperature or settings.IBM_GRANITE_TEMPERATURE,
                    "decoding_method": "greedy",
                },
            )
            response = model.generate_text(prompt=prompt)
            return response.strip()
        except Exception as exc:
            logger.error("Granite generation error: %s", exc)
            return ""

    async def generate_json(
        self,
        prompt: str,
        fallback: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Generate and parse a JSON response from Granite.
        Returns `fallback` dict if generation fails or output is not valid JSON.
        """
        raw = await self.generate(prompt)
        if not raw:
            return fallback or {}
        # Extract JSON block if surrounded by markdown fences
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("Granite returned non-JSON output; using fallback.")
            return fallback or {}


# Module-level singleton
_client: GraniteClient | None = None


def get_granite_client() -> GraniteClient:
    global _client
    if _client is None:
        _client = GraniteClient()
    return _client
