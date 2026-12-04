
"""Provider-compatible structured LLM client for LexForge.

Supports local Ollama and optional Gemini, with deterministic fallback.
"""

from __future__ import annotations

from typing import Optional, Tuple, Type, TypeVar

import httpx
from pydantic import BaseModel

from ..config import settings

try:
    from google import genai
    from google.genai import types
except ImportError:  # pragma: no cover
    genai = None
    types = None


T = TypeVar("T", bound=BaseModel)


class LLMNotConfiguredError(RuntimeError):
    """Raised when the selected LLM provider is unavailable."""


class GeminiClient:
    """Backward-compatible client supporting Ollama and Gemini."""

    def __init__(self) -> None:
        self._client = None

    def _provider(self) -> str:
        return settings.llm_provider

    def is_ready(self) -> bool:
        provider = self._provider()

        if provider == "ollama":
            try:
                response = httpx.get(
                    f"{settings.ollama_base_url}/api/tags",
                    timeout=3.0,
                )
                response.raise_for_status()
                models = response.json().get("models", [])
                return any(
                    model.get("name") == settings.ollama_model
                    or model.get("name", "").startswith(
                        settings.ollama_model.split(":")[0] + ":"
                    )
                    for model in models
                )
            except (httpx.HTTPError, ValueError, TypeError):
                return False

        if provider == "gemini":
            return bool(settings.is_gemini_configured and genai is not None)

        return False

    def _get_gemini_client(self):
        if genai is None or types is None:
            raise LLMNotConfiguredError(
                "The google-genai package is unavailable."
            )

        if not settings.is_gemini_configured:
            raise LLMNotConfiguredError(
                "GEMINI_API_KEY is not configured."
            )

        if self._client is None:
            self._client = genai.Client(
                api_key=settings.gemini_api_key
            )

        return self._client

    def _generate_ollama(
        self,
        prompt: str,
        response_schema: Type[T],
    ) -> T:
        """Generate and validate structured JSON using local Ollama."""

        payload = {
            "model": settings.ollama_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are LexForge, a regulatory analysis assistant. "
                        "Return only valid JSON matching the supplied schema. "
                        "Do not invent legal sources, citations, quotations, "
                        "or legal provisions. If evidence is insufficient, "
                        "state that clearly in the appropriate fields."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "format": response_schema.model_json_schema(),
            "stream": False,
            "options": {
                "temperature": 0.1,
            },
        }

        response = httpx.post(
            f"{settings.ollama_base_url}/api/chat",
            json=payload,
            timeout=180.0,
        )
        response.raise_for_status()

        result = response.json()
        content = result.get("message", {}).get("content", "")

        if not content:
            raise RuntimeError("Ollama returned an empty response.")

        return response_schema.model_validate_json(content)

    def generate_structured(
        self,
        prompt: str,
        response_schema: Type[T],
    ) -> T:
        """Generate structured output with the configured provider."""

        provider = self._provider()

        if provider == "ollama":
            return self._generate_ollama(prompt, response_schema)

        if provider == "gemini":
            client = self._get_gemini_client()

            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=response_schema,
                    temperature=0.1,
                ),
            )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response.")

            return response_schema.model_validate_json(response.text)

        raise LLMNotConfiguredError(
            f"Unsupported LLM provider: {provider}"
        )

    def try_generate_structured(
        self,
        prompt: str,
        response_schema: Type[T],
    ) -> Tuple[Optional[T], str, str]:
        """Return structured output or a safe deterministic fallback."""

        provider = self._provider()

        try:
            if not self.is_ready():
                return (
                    None,
                    "deterministic_fallback",
                    f"{provider} is unavailable or its model is not installed; "
                    "used deterministic fallback.",
                )

            parsed = self.generate_structured(prompt, response_schema)

            model_name = (
                settings.ollama_model
                if provider == "ollama"
                else settings.gemini_model
            )

            return (
                parsed,
                provider,
                f"Synthesized with {provider} ({model_name}).",
            )

        except Exception as exc:  # noqa: BLE001
            return (
                None,
                "deterministic_fallback",
                f"{provider} unavailable ({type(exc).__name__}); "
                "used deterministic fallback.",
            )


# Preserve existing imports used by all six agents and tests.
gemini_client = GeminiClient()
