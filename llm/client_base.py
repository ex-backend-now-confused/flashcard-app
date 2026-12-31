"""The port: what this app asks of anything that generates text.

SKELETON — names and signatures only, recording a decision. No logic yet.

Extraction depends on this interface, not on a vendor SDK, so swapping one
adapter for another changes a line of wiring and no extraction code.

A port, not a strategy. The adapters are not alternatives to pick between per
document; they are the same capability obtained from different places, and
one is in use at a time.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

from llm.llm_result import Completion

T = TypeVar("T", bound=BaseModel)


class LLMError(Exception):
    """A model call failed. The message is meant for a person to read."""


class LLMClient(ABC):
    """One capability: given a prompt and a schema, return an instance of it."""

    @property
    def name(self) -> str:
        return type(self).__name__

    @abstractmethod
    def structured(self, system: str, user: str, schema: type[T]) -> Completion:
        """Call the model and parse the reply into `schema`. Raises LLMError."""

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Token count for THIS model's tokenizer, not a general one."""
