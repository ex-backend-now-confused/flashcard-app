"""Chunks in, cards out.

One model call per chunk per level. No caching and no concurrency yet; both
are in MIGRATION.md's backlog with the trigger that should add them.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from chunking import Chunk
from config import EXTRACTION_WORKERS
from extraction.dedup import dedup
from extraction.dispatch_to_builder import builder_for
from llm import LLMClient, LLMError
from schema import CardBase


class ExtractionError(Exception):
    """Cards could not be extracted. The message is meant for a person."""


@dataclass
class ExtractedCards:
    """The cards from one run, and what it cost."""

    cards: list[CardBase] = field(default_factory=list)
    level: int = 0
    prompt_version: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0
    duplicates: int = 0  # cards dropped for repeating an earlier one


class CardExtractor:
    """Turns chunks into cards with one model and one prompt level."""

    def __init__(
        self, client: LLMClient, level: int, workers: int | None = None
    ) -> None:
        self.client = client
        self.builder = builder_for(level)
        self.workers = workers or EXTRACTION_WORKERS

    def from_chunk(self, chunk: Chunk) -> ExtractedCards:
        """One chunk, one call."""
        prompt = self.builder.build(chunk)
        started = time.perf_counter()
        try:
            completion = self.client.structured(
                prompt.system, prompt.user, self.builder.schema
            )
        except LLMError as exc:
            raise ExtractionError(f"chunk {chunk.index}: {exc}") from exc

        return ExtractedCards(
            cards=list(completion.value.cards),
            level=self.builder.level,
            prompt_version=prompt.version,
            input_tokens=completion.usage.input_tokens,
            output_tokens=completion.usage.output_tokens,
            seconds=time.perf_counter() - started,
        )

    def from_chunks(self, chunks: list[Chunk]) -> ExtractedCards:
        """Every chunk, one call each, run in parallel.

        map() yields results in the order the chunks were given, not the
        order the calls finished, so the same document always produces the
        same card order.
        """
        total = ExtractedCards(
            level=self.builder.level, prompt_version=self.builder.version
        )
        if not chunks:
            return total

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            for extracted in pool.map(self.from_chunk, chunks):
                total.cards.extend(extracted.cards)
                total.input_tokens += extracted.input_tokens
                total.output_tokens += extracted.output_tokens

        # Wall-clock, not the sum of the calls: with workers > 1 the calls
        # overlap, so adding them up would overstate the wait.
        total.seconds = time.perf_counter() - started
        total.cards, total.duplicates = dedup(total.cards)
        return total
