"""Level 1: one fact per card, answered by a recall cue."""

from __future__ import annotations

from config import L1_DENSITY, ceiling_of_cards_for
from extraction.prompt_builder_base import PromptBuilder
from schema import L1Cards


class L1PromptBuilder(PromptBuilder):
    level = 1
    version = "l1_v1"
    ceiling = ceiling_of_cards_for(L1_DENSITY)

    @property
    def schema(self) -> type:
        return L1Cards

    def rules(self) -> str:
        return (
            "- One atomic fact per card. Split anything with two facts in it.\n"
            "- The answer is one or two lines and is the whole answer."
        )
