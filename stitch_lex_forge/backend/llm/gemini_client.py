"""Gemini API wrapper using google-genai with safe configuration checks and controlled fallback."""

from __future__ import annotations

from typing import Optional, Tuple, Type, TypeVar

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
    """Raised when GEMINI_API_KEY is missing or google-genai is unavailable."""


class GeminiClient:
    """Thin client around google-genai supporting Pydantic structured outputs."""

    def __init__(self) -> None:
        self._client = None

    def is_ready(self) -> bool:
        return bool(settings.is_gemini_configured and genai is not None)

    def _get_client(self):
        if genai is None:
            raise LLMNotConfiguredError(
                "The 'google-genai' package is not installed. Run pip install -r backend/requirements.txt."
            )
        if not settings.is_gemini_configured:
            raise LLMNotConfiguredError(
                "GEMINI_API_KEY is not configured. Using deterministic evidence-grounded fallback."
            )
        if self._client is None:
            self._client = genai.Client(api_key=settings.gemini_api_key)
        return self._client

    def generate_structured(self, prompt: str, response_schema: Type[T]) -> T:
        """Invoke Gemini and validate output strictly against a Pydantic schema."""
        client = self._get_client()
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
            raise RuntimeError("Gemini returned an empty response payload.")
        return response_schema.model_validate_json(response.text)

    def try_generate_structured(
        self, prompt: str, response_schema: Type[T]
    ) -> Tuple[Optional[T], str, str]:
        """Attempt Gemini structured generation; return (None, 'deterministic_fallback', note) if unavailable."""
        if not self.is_ready():
            return (
                None,
                "deterministic_fallback",
                "GEMINI_API_KEY not configured; used deterministic corpus-grounded synthesis.",
            )
        try:
            parsed = self.generate_structured(prompt, response_schema)
            return parsed, "gemini", f"Synthesized with Gemini ({settings.gemini_model})."
        except Exception as exc:  # noqa: BLE001
            # Never leak API keys or raw sensitive config in fallback notes
            return (
                None,
                "deterministic_fallback",
                f"Gemini unavailable ({type(exc).__name__}); used deterministic corpus-grounded fallback.",
            )


gemini_client = GeminiClient()
