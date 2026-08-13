"""
IBM Granite LLM provider — wraps the existing GraniteClient behind BaseLLMProvider.
The original GraniteClient is preserved unchanged; this is a thin adapter.
"""
from app.services.llm.base import BaseLLMProvider
from app.utils.logger import get_logger

logger = get_logger(__name__)


class GraniteProvider(BaseLLMProvider):
    """Adapts the existing GraniteClient to the BaseLLMProvider interface."""

    def __init__(self) -> None:
        from app.services.llm.granite_client import get_granite_client
        self._client = get_granite_client()

    @property
    def available(self) -> bool:
        return self._client.available

    @property
    def provider_name(self) -> str:
        return "granite"

    async def generate(
        self,
        prompt: str,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        return await self._client.generate(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )

    async def chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        # Granite uses a single prompt string; collapse messages to text
        combined = "\n".join(
            f"{m['role'].capitalize()}: {m['content']}" for m in messages
        )
        return await self._client.generate(
            prompt=combined,
            max_tokens=max_tokens,
            temperature=temperature,
        )
