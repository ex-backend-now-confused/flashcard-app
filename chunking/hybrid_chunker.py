"""Structure-aware chunking with a token budget."""

from __future__ import annotations

import time

from config import (
    CHUNK_FENCE_MERGE_LIMIT,
    CHUNK_MAX_TOKENS,
    CHUNK_MERGE_PEERS,
    CHUNK_MIN_TOKENS,
    TOKENIZER_MODEL,
)
from chunking.chunker_base import Chunk, ChunkedDocument, Chunker, ChunkerError
from parsing import ParsedDocument


class DoclingHybridChunker(Chunker):
    """Wraps Docling's HybridChunker, which does four things:

    - walks to leaf sections, the deepest headings that hold text;
    - merges undersized siblings under the same parent, never across parents,
      so a chunk stays on one topic (merge_peers);
    - splits oversized sections, recursing paragraph then sentence then word
      until the piece fits the budget;
    - carries the heading path, so a chunk arrives with its context.

    Tokens are counted with the extraction model's own tokenizer, so "fits in
    a chunk" and "fits in the prompt" mean the same thing.

    Deterministic: the same document gives the same chunks every run. That is
    what lets a coverage result be attributed to a chunk and stay valid.
    """

    def __init__(self, max_tokens: int | None = None) -> None:
        self.max_tokens = max_tokens or CHUNK_MAX_TOKENS
        self._chunkers: dict[int, object] = {}
        self._tokenizers: dict[int, object] = {}

    def _get(self, max_tokens: int):
        if max_tokens not in self._chunkers:
            import tiktoken
            from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
            from docling_core.transforms.chunker.tokenizer.openai import OpenAITokenizer

            tokenizer = OpenAITokenizer(
                tokenizer=tiktoken.encoding_for_model(TOKENIZER_MODEL),
                max_tokens=max_tokens,
            )
            self._tokenizers[max_tokens] = tokenizer
            self._chunkers[max_tokens] = HybridChunker(
                tokenizer=tokenizer, merge_peers=CHUNK_MERGE_PEERS
            )
        return self._chunkers[max_tokens], self._tokenizers[max_tokens]

    def chunk(
        self, parsed: ParsedDocument, *, max_tokens: int | None = None
    ) -> ChunkedDocument:
        budget = max_tokens or self.max_tokens
        chunker, tokenizer = self._get(budget)

        started = time.perf_counter()
        try:
            chunks = []
            for i, raw in enumerate(chunker.chunk(parsed.document)):
                # contextualize() prefixes the heading path. That prefix is
                # what the extraction prompt sees, so it is what gets counted.
                text = chunker.contextualize(raw)
                chunks.append(
                    Chunk(
                        text=text,
                        tokens=tokenizer.count_tokens(text),
                        index=i,
                        headings=list(getattr(raw.meta, "headings", None) or []),
                        pages=_pages_of(raw),
                    )
                )
            chunks = _close_open_fences(chunks, tokenizer.count_tokens, budget)
            chunks, merged = _merge_undersized(chunks, tokenizer.count_tokens)
        except Exception as exc:
            raise ChunkerError(f"could not chunk {parsed.source_name}: {exc}") from exc

        return ChunkedDocument(
            source_name=parsed.source_name,
            chunks=chunks,
            chunker=self.name,
            seconds=time.perf_counter() - started,
            merged=merged,
        )


def _has_open_fence(text: str) -> bool:
    """Whether a code fence is opened in this text and not closed."""
    return text.count("```") % 2 == 1


def _close_open_fences(
    chunks: list[Chunk], count_tokens, budget: int
) -> list[Chunk]:
    """Merge a chunk that ends mid-code-block into the chunks that follow.

    The splitter treats a fence as ordinary text, so a long code block can be
    cut in half and neither half is runnable or explainable. Merging stops at
    CHUNK_FENCE_MERGE_LIMIT times the budget, so one very large block cannot
    swallow the rest of the document.
    """
    ceiling = budget * CHUNK_FENCE_MERGE_LIMIT
    kept: list[Chunk] = []
    pending: Chunk | None = None

    for chunk in chunks:
        if pending is not None:
            chunk = _join(pending, chunk, count_tokens)
            pending = None
        if _has_open_fence(chunk.text) and chunk.tokens < ceiling:
            pending = chunk
            continue
        kept.append(chunk)

    if pending is not None:  # fence never closed, or the ceiling was reached
        kept.append(pending)

    for position, chunk in enumerate(kept):
        chunk.index = position
    return kept


def _merge_undersized(chunks: list[Chunk], count_tokens) -> tuple[list[Chunk], int]:
    """Fold chunks below CHUNK_MIN_TOKENS into their neighbour.

    A fragment too small to make a card still costs a full extraction call,
    and inflates the denominator of any per-chunk measurement. Forward by
    default; the last chunk has no next one, so it folds backward.

    Headings and pages are unioned, order preserved, because the fragment
    usually has neither and the neighbour usually has both.

    Returns the chunks, re-indexed, and how many were merged away.
    """
    kept: list[Chunk] = []
    carried: Chunk | None = None  # an undersized chunk waiting for a neighbour
    merged = 0

    for chunk in chunks:
        if carried is not None:
            chunk = _join(carried, chunk, count_tokens)
            carried = None
            merged += 1
        if chunk.tokens < CHUNK_MIN_TOKENS:
            carried = chunk
            continue
        kept.append(chunk)

    if carried is not None:  # trailing fragment: fold into the previous chunk
        if kept:
            kept[-1] = _join(kept[-1], carried, count_tokens)
            merged += 1
        else:
            kept.append(carried)  # the whole document is one small chunk

    for position, chunk in enumerate(kept):
        chunk.index = position
    return kept, merged


def _join(first: Chunk, second: Chunk, count_tokens) -> Chunk:
    """One chunk from two, in document order, with their metadata unioned."""
    text = f"{first.text}\n\n{second.text}"
    return Chunk(
        text=text,
        tokens=count_tokens(text),
        index=first.index,
        headings=_union(first.headings, second.headings),
        pages=sorted(set(first.pages) | set(second.pages)),
    )


def _union(first: list[str], second: list[str]) -> list[str]:
    """Both lists, in order, without repeats."""
    out = list(first)
    out.extend(h for h in second if h not in out)
    return out


def _pages_of(raw) -> list[int]:
    """Page numbers the chunk's items came from, in order, without repeats."""
    pages: list[int] = []
    for item in getattr(raw.meta, "doc_items", None) or []:
        for prov in getattr(item, "prov", None) or []:
            page = getattr(prov, "page_no", None)
            if page is not None and page not in pages:
                pages.append(page)
    return sorted(pages)
