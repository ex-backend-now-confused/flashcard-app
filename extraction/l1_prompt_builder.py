"""Level 1: one fact per card, answered by a recall cue."""

from __future__ import annotations

from config import L1_DENSITY, L1_TOKENS_PER_CARD, ceiling_of_cards_for
from extraction.prompt_builder_base import PromptBuilder
from schema import L1Cards


class L1PromptBuilder(PromptBuilder):
    level = 1
    version = "l1_v2"
    ceiling = ceiling_of_cards_for(L1_DENSITY)
    tokens_per_card = L1_TOKENS_PER_CARD

    @property
    def schema(self) -> type:
        return L1Cards

    def card_generation_do_rules(self) -> list[str]:
        return [
            "Put exactly one fact in each card.",
            "Answer in one or two lines, and let that be the whole answer.",
            "Choose the facts a reader needs in order to understand this text.",
            "Spread the cards across the whole text, so together they cover what it is about.",
        ]

    def card_generation_dont_rules(self) -> list[str]:
        return [
            "Do not put two facts in one card; write two cards instead.",
            "Do not write a card whose answer needs a paragraph; that is level 2.",
        ]
