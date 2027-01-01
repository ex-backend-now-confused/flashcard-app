"""Picking the model client."""

from __future__ import annotations

from config import LLM_PROVIDER
from llm.client_base import LLMClient
from llm.local_client import LocalModelClient
from llm.openai_client import OpenAIClient

CLIENTS: dict[str, type[LLMClient]] = {
    "openai": OpenAIClient,
    "local": LocalModelClient,
}


def client_for(provider: str | None = None) -> LLMClient:
    """A client for the named provider, or the configured one."""
    name = provider or LLM_PROVIDER
    try:
        return CLIENTS[name]()
    except KeyError:
        raise ValueError(
            f"unknown LLM provider {name!r}; expected one of: "
            f"{', '.join(sorted(CLIENTS))}"
        ) from None
