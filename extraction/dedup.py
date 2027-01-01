"""Removing cards that say the same thing.

Each chunk is a separate model call, so a call cannot see what another
produced. The prompt rule against duplicates holds within one call and
cannot hold across them.
"""

from __future__ import annotations

import hashlib
import re

from schema import CardBase


def card_id(question: str, topic: str) -> str:
    """Identity of a card: the first 16 hex characters of sha256.

    Content-addressed, like Chunk.chunk_id. Case and spacing are normalised
    so two calls phrasing the same question differently still collide.
    """
    key = re.sub(r"\s+", " ", f"{question.lower().strip()}|{topic.lower().strip()}")
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def dedup(cards: list[CardBase]) -> tuple[list[CardBase], int]:
    """Keep the first card per id. Returns the cards and how many were dropped."""
    seen: set[str] = set()
    kept: list[CardBase] = []
    for card in cards:
        identity = card_id(card.question, card.topic)
        if identity in seen:
            continue
        seen.add(identity)
        kept.append(card)
    return kept, len(cards) - len(kept)
