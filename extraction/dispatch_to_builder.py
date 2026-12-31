"""Picking the prompt builder for a card level."""

from __future__ import annotations

from extraction.l1_prompt_builder import L1PromptBuilder
from extraction.l2_prompt_builder import L2PromptBuilder
from extraction.prompt_builder_base import PromptBuilder

BUILDERS: dict[int, PromptBuilder] = {
    1: L1PromptBuilder(),
    2: L2PromptBuilder(),
}


def builder_for(level: int) -> PromptBuilder:
    """The builder for a level, or ValueError if there is none."""
    try:
        return BUILDERS[level]
    except KeyError:
        raise ValueError(f"no prompt builder for level {level}") from None
