"""Card models, and the batch each extraction call returns.

L1Card and L2Card are CardBase plus an answer of that depth. L1Cards and
L2Cards hold a list of them, and are what a model call is asked to return.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, computed_field

from schema.answer import L1Answer, L2Answer
from schema.base import CardBase


class L1Card(CardBase):
    """A card answered by a recall cue."""

    answer: L1Answer

    @computed_field
    @property
    def level(self) -> int:
        """1. Derived from the class, so it cannot disagree with the answer."""
        return 1


class L2Card(CardBase):
    """A card answered by a cue plus a paragraph."""

    answer: L2Answer

    @computed_field
    @property
    def level(self) -> int:
        """2. Derived from the class, so it cannot disagree with the answer."""
        return 2


class L1Cards(BaseModel):
    """What one L1 extraction call returns."""

    cards: list[L1Card] = Field(
        default_factory=list,
        description=(
            "Distinct recall cues covering the source, one fact per card, with no "
            "fact repeated in different words. Include cautions, caveats and "
            "role splits where the source states them. Return an empty list if "
            "nothing in the source qualifies; never pad."
        ),
    )


class L2Cards(BaseModel):
    """What one L2 extraction call returns."""

    cards: list[L2Card] = Field(
        default_factory=list,
        description=(
            "Cards for the facts that need a paragraph rather than a cue — "
            "mechanisms, comparisons, and reasoning that a single line cannot "
            "carry. Return an empty list when the source has none."
        ),
    )
