"""Structure-aware chunking with a token budget."""

from __future__ import annotations

import time

from config import CHUNK_MAX_TOKENS, CHUNK_MERGE_PEERS, TOKENIZER_MODEL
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
        except Exception as exc:
            raise ChunkerError(f"could not chunk {parsed.source_name}: {exc}") from exc

        return ChunkedDocument(
            source_name=parsed.source_name,
            chunks=chunks,
            chunker=self.name,
            seconds=time.perf_counter() - started,
        )


def _pages_of(raw) -> list[int]:
    """Page numbers the chunk's items came from, in order, without repeats."""
    pages: list[int] = []
    for item in getattr(raw.meta, "doc_items", None) or []:
        for prov in getattr(item, "prov", None) or []:
            page = getattr(prov, "page_no", None)
            if page is not None and page not in pages:
                pages.append(page)
    return sorted(pages)
