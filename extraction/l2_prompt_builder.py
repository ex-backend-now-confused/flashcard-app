"""Level 2: a mechanism or comparison that a cue cannot carry."""

from __future__ import annotations

from config import L2_DENSITY, ceiling_of_cards_for
from extraction.prompt_builder_base import PromptBuilder
from schema import L2Cards


class L2PromptBuilder(PromptBuilder):
    level = 2
    version = "l2_v1"
    ceiling = ceiling_of_cards_for(L2_DENSITY)

    @property
    def schema(self) -> type:
        return L2Cards

    def rules(self) -> str:
        return (
            "- Only facts needing a paragraph: a mechanism, a comparison, a\n"
            "  piece of reasoning. Anything a single line answers is level 1.\n"
            "- `explanation` is that paragraph.\n"
            "- `brief` is a cue that stands alone, shown before the paragraph."
        )
