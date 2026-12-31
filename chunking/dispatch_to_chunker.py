"""Picking the chunker for a document."""

from __future__ import annotations

from chunking.chunker_base import ChunkedDocument, Chunker, ChunkerError
from chunking.hybrid_chunker import DoclingHybridChunker
from parsing import ParsedDocument

# Order matters: the first chunker that accepts the document wins. One entry
# today; the LLM-boundary chunker for documents with no usable headings goes
# before this one when it exists.
CHUNKERS: tuple[Chunker, ...] = (DoclingHybridChunker(),)


def chunker_for(parsed: ParsedDocument) -> Chunker:
    """The chunker that handles this document, or ChunkerError if none does."""
    for chunker in CHUNKERS:
        if chunker.can_chunk(parsed):
            return chunker
    raise ChunkerError(f"no chunker for {parsed.source_name}")


def chunk(
    parsed: ParsedDocument, *, max_tokens: int | None = None
) -> ChunkedDocument:
    """Split a parsed document into chunks.

    max_tokens overrides CHUNK_MAX_TOKENS for this call, so a size sweep is
    one argument rather than a second code path.
    """
    chunker = chunker_for(parsed)
    if max_tokens is None:
        return chunker.chunk(parsed)
    return chunker.chunk(parsed, max_tokens=max_tokens)
