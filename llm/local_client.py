"""Adapter: a model running on this machine.

SKELETON — no logic yet.

Structured output is enforced by a grammar constraining generation rather
than by a provider. The weaker guarantee shows up as a parse failure, not as
a worse card, so it is caught rather than silently absorbed.
"""

from __future__ import annotations

from llm.client_base import LLMClient


class LocalModelClient(LLMClient):
    """Runs a local model and constrains its output to the schema."""
