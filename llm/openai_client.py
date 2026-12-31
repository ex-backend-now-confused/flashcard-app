"""Adapter: the OpenAI API.

SKELETON — no logic yet.

Structured output is enforced by the provider, so a reply either matches the
schema or the call fails. That guarantee is the thing the local adapter
cannot offer.
"""

from __future__ import annotations

from llm.client_base import LLMClient


class OpenAIClient(LLMClient):
    """Calls the OpenAI API with a JSON schema derived from the model."""
