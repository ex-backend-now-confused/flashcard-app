"""Card schemas.

    CardBase                      fields shared by every card, without the answer
    L1Answer, L1Card, L1Cards     answer is a recall cue
    L2Answer, L2Card, L2Cards     answer is a cue plus a paragraph

The plural models are the batch one extraction call returns.
"""

from schema.answer import L1Answer, L2Answer
from schema.base import CardBase
from schema.card import L1Card, L1Cards, L2Card, L2Cards

__all__ = [
    "CardBase",
    "L1Answer",
    "L1Card",
    "L1Cards",
    "L2Answer",
    "L2Card",
    "L2Cards",
]
