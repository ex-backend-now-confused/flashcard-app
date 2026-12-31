"""A parsed document in, chunks out.

    Chunker            base class: a parsed document in, chunks out
    Chunk              one piece, with its tokens, index, headings and pages
    ChunkedDocument    the chunks from one document
    DoclingHybridChunker   structure-aware, token-budgeted, deterministic
    chunk()            picks the chunker and runs it
"""

from chunking.chunker_base import (
    Chunk,
    ChunkedDocument,
    Chunker,
    ChunkerError,
    content_id,
)
from chunking.dispatch_to_chunker import CHUNKERS, chunk, chunker_for
from chunking.hybrid_chunker import DoclingHybridChunker

__all__ = [
    "CHUNKERS",
    "Chunk",
    "ChunkedDocument",
    "Chunker",
    "ChunkerError",
    "DoclingHybridChunker",
    "chunk",
    "chunker_for",
    "content_id",
]
