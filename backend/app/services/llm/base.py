"""
Abstract base class for LLM providers.
All providers (Groq, Granite, future providers) implement this interface.
Agents and the orchestrator depend only on this interface — never on a
concrete provider directly.
"""
from abc import ABC, abstractmethod
from typing import Any


class BaseLLMProvider(ABC):
    """Common interface every LLM backend must satisfy."""

    @property
    @abstractmethod
    def available(self) -> bool:
        """Return True only when the provider is fully configured and reachable."""
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider label used in logs."""
        ...

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """
        Generate a plain-text completion.
        Must return an empty string (not raise) on any failure so callers
        can fall back to rule-based logic gracefully.
        """
        ...

    @abstractmethod
    async def chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """
        Chat-completion interface (list of {role, content} dicts).
        Preferred over generate() for conversation-style prompts.
        Must return empty string on failure.
        """
        ...

    async def generate_json(
        self,
        prompt: str,
        fallback: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Call generate() then parse the output as JSON.
        Strips markdown code fences automatically.
        Returns `fallback` (default {}) on any parsing failure.
        Never raises.
        """
        import json

        raw = await self.generate(prompt)
        if not raw:
            return fallback or {}

        # Strip markdown fences if present
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            from app.utils.logger import get_logger
            get_logger(__name__).warning(
                "[%s] Non-JSON output from LLM; using fallback.", self.provider_name
            )
            return fallback or {}

    async def chat_json(
        self,
        messages: list[dict[str, str]],
        fallback: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Call chat() then parse the output as JSON.
        Returns `fallback` on any parsing failure.
        """
        import json

        raw = await self.chat(messages)
        if not raw:
            return fallback or {}

        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            from app.utils.logger import get_logger
            get_logger(__name__).warning(
                "[%s] Non-JSON chat output; using fallback.", self.provider_name
            )
            return fallback or {}
