"""Level 2: a mechanism or comparison that a cue cannot carry."""

from __future__ import annotations

from config import L2_DENSITY, L2_TOKENS_PER_CARD, ceiling_of_cards_for
from extraction.prompt_builder_base import PromptBuilder
from schema import L2Cards


class L2PromptBuilder(PromptBuilder):
    level = 2
    version = "l2_v2"
    ceiling = ceiling_of_cards_for(L2_DENSITY)
    tokens_per_card = L2_TOKENS_PER_CARD

    @property
    def schema(self) -> type:
        return L2Cards

    def card_generation_do_rules(self) -> list[str]:
        return [
            "Write a card when an idea needs a paragraph to answer: a mechanism, a comparison, or a line of reasoning.",
            "Put that paragraph in `explanation`.",
            "Put a one-line cue in `brief`, written to make sense before the paragraph is read.",
            "Choose the ideas this text turns on.",
        ]

    def card_generation_dont_rules(self) -> list[str]:
        return [
            "Do not write a card whose answer fits in one line; that is level 1.",
            "Do not restate a single fact at paragraph length.",
        ]
