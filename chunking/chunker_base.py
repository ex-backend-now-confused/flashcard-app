"""What every chunker is and what it returns.

A chunker takes a parsed document and splits it into pieces small enough for
one extraction call. Nothing here parses files or calls a model.
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from parsing import ParsedDocument


def content_id(text: str) -> str:
    """A chunk's identity: the first 16 hex characters of sha256(text).

    Content-addressed, not positional. Inserting a section above a chunk does
    not change the chunk's id; editing its text does. That is what makes a
    coverage result for one chunk valid until that chunk itself changes.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


@dataclass
class Chunk:
    """One piece of a document, with where it came from."""

    text: str  # includes the heading path, as the extractor will see it
    tokens: int
    index: int  # position in the document, 0-based
    headings: list[str] = field(default_factory=list)
    pages: list[int] = field(default_factory=list)

    @property
    def chunk_id(self) -> str:
        """Stable across runs; changes when the text changes."""
        return content_id(self.text)


@dataclass
class ChunkedDocument:
    """The chunks from one document, and how they were produced."""

    source_name: str
    chunks: list[Chunk]
    chunker: str
    seconds: float
    merged: int = 0  # chunks merged into a neighbour for being too small

    @property
    def token_range(self) -> tuple[int, int]:
        """Smallest and largest chunk, for reporting. (0, 0) if empty."""
        if not self.chunks:
            return (0, 0)
        sizes = [c.tokens for c in self.chunks]
        return (min(sizes), max(sizes))


class ChunkerError(Exception):
    """A document could not be chunked. The message is meant for a person."""


class Chunker(ABC):
    """Base class: a parsed document in, chunks out."""

    @property
    def name(self) -> str:
        """Goes into ChunkedDocument.chunker, so a result says what produced it."""
        return type(self).__name__

    def can_chunk(self, parsed: ParsedDocument) -> bool:
        """Whether this chunker handles the document. Default: anything."""
        return True

    @abstractmethod
    def chunk(
        self, parsed: ParsedDocument, *, max_tokens: int | None = None
    ) -> ChunkedDocument:
        """Split the document. Raises ChunkerError if it cannot be split.

        max_tokens overrides the configured budget for one call.
        """
