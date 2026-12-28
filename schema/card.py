"""Card models. L1Card and L2Card are CardBase plus an answer of that depth."""

from __future__ import annotations

from schema.answer import L1Answer, L2Answer
from schema.base import CardBase


class L1Card(CardBase):
    """A card answered by a recall cue."""

    answer: L1Answer


class L2Card(CardBase):
    """A card answered by a cue plus a paragraph."""

    answer: L2Answer
