"""What crosses the boundary: the data a model call returns.

Kept apart from the port and the adapters because every one of them touches
these, and they say nothing about where the text came from.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


@dataclass
class Usage:
    """What one call consumed. Filled by the adapter, read by cost tracking."""

    input_tokens: int
    output_tokens: int
    seconds: float


@dataclass
class Completion:
    """A structured result, with what it cost to get it."""

    value: BaseModel
    usage: Usage
