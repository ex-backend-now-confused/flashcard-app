"""Card schemas.

    CardBase            fields shared by every card, without the answer
    L1Answer, L1Card    answer is a recall cue
    L2Answer, L2Card    answer is a cue plus a paragraph
"""

from schema.answer import L1Answer, L2Answer
from schema.base import CardBase
from schema.card import L1Card, L2Card

__all__ = [
    "CardBase",
    "L1Answer",
    "L1Card",
    "L2Answer",
    "L2Card",
]
