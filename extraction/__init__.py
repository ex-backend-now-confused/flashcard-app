"""Chunks in, cards out.

    Prompt           the two messages for one call, with a version
    PromptBuilder    base class: one builder per card level
    L1PromptBuilder  one atomic fact per card
    L2PromptBuilder  a mechanism or comparison, cue plus paragraph
    CardExtractor    builder + LLMClient, chunk in, ExtractedCards out
"""

from extraction.card_extractor import CardExtractor, ExtractedCards, ExtractionError
from extraction.dedup import card_id, dedup
from extraction.dispatch_to_builder import BUILDERS, builder_for
from extraction.l1_prompt_builder import L1PromptBuilder
from extraction.l2_prompt_builder import L2PromptBuilder
from extraction.prompt import Prompt
from extraction.prompt_builder_base import (
    CARD_WRITING_OBJECTIVE,
    SHARED_DO_RULES_FOR_CARDS,
    SHARED_DONT_RULES_FOR_CARDS,
    PromptBuilder,
)

__all__ = [
    "BUILDERS",
    "CardExtractor",
    "ExtractedCards",
    "ExtractionError",
    "L1PromptBuilder",
    "L2PromptBuilder",
    "Prompt",
    "PromptBuilder",
    "CARD_WRITING_OBJECTIVE",
    "SHARED_DO_RULES_FOR_CARDS",
    "SHARED_DONT_RULES_FOR_CARDS",
    "builder_for",
    "card_id",
    "dedup",
]
