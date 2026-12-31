"""How many cards a chunk may yield.

A vocabulary, not a rule: the labels are what the extraction prompt is given,
and what a setting holds. What a setting is allowed to hold is validation.py.
"""

from __future__ import annotations

from enum import Enum


class Density(str, Enum):
    """A ceiling on cards per chunk, not a quota."""

    FEW = "few"
    BALANCED = "balanced"
    MORE = "more"

    @property
    def ceiling_of_cards(self) -> int:
        return _CEILING_OF_CARDS[self]


_CEILING_OF_CARDS: dict[Density, int] = {
    Density.FEW: 5,
    Density.BALANCED: 10,
    Density.MORE: 20,
}


def ceiling_of_cards_for(density: Density | int) -> int:
    """The numeric ceiling for a label or an explicit count."""
    return max(0, density) if isinstance(density, int) else density.ceiling_of_cards
