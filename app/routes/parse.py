"""The parsing probe: upload a file, see the Markdown and the chunks.

Nothing feeds into the card flow yet. This exists to measure what parsing and
chunking cost on the deployed instance rather than on a laptop, and to make
the chunk budget adjustable without an edit.
"""

from __future__ import annotations

import shutil
import tempfile
from html import escape
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import HTMLResponse

from app.views import page, plural
from chunking import ChunkedDocument, ChunkerError, chunk
from config import CHUNK_MAX_TOKENS
from parsing import ParsedDocument, ParserError, parse, supported_suffixes

router = APIRouter()

PREVIEW_CHARS = 4000  # of Markdown shown
CHUNK_PREVIEW_CHARS = 80  # of each chunk shown in the table


# --- The form -------------------------------------------------------------


def _form(max_tokens: int) -> str:
    return (
        "<p>Upload a document and see the Markdown it becomes, then the chunks "
        "that Markdown is split into. Nothing is stored and no cards are made.</p>"
        f"<p>Accepted: {', '.join(supported_suffixes())}. PDFs and photos take "
        "longer: neither holds headings, so a model has to recover the structure "
        "first.</p>"
        '<form method="post" action="/parse" enctype="multipart/form-data">'
        '<input type="file" name="upload" required>'
        '<label for="max_tokens">max tokens per chunk</label> '
        f'<input type="number" id="max_tokens" name="max_tokens" '
        f'value="{max_tokens}" min="128" max="16384" step="128">'
        '<button type="submit">Parse and chunk</button></form>'
    )


# --- Rendering ------------------------------------------------------------


def _parse_summary(parsed: ParsedDocument) -> str:
    return (
        f'<p class="stat"><strong>{escape(parsed.source_name)}</strong> — '
        f"{parsed.parser} in {parsed.seconds:.2f}s, "
        f"{len(parsed.markdown):,} characters of Markdown.</p>"
    )


def _markdown_block(parsed: ParsedDocument) -> str:
    body = escape(parsed.markdown[:PREVIEW_CHARS])
    if len(parsed.markdown) > PREVIEW_CHARS:
        body += "\n\n[... truncated for display]"
    return f"<h2>Markdown</h2><pre>{body}</pre>"


def _chunk_block(chunked: ChunkedDocument, max_tokens: int) -> str:
    low, high = chunked.token_range
    summary = (
        f'<p class="stat">{chunked.chunker} in {chunked.seconds:.2f}s — '
        f"<strong>{plural(len(chunked.chunks), 'chunk')}</strong> at a budget of "
        f"{max_tokens} tokens, {low}–{high} tokens each"
        + (f", {chunked.merged} merged as too small" if chunked.merged else "")
        + ".</p>"
    )
    rows = "".join(
        f'<tr><td class="num">{c.index}</td>'
        f'<td class="num">{c.tokens}</td>'
        f"<td><code>{c.chunk_id}</code></td>"
        f"<td>{escape(' › '.join(c.headings)) or '—'}</td>"
        f"<td class=\"num\">{', '.join(str(p) for p in c.pages) or '—'}</td>"
        f"<td>{escape(c.text[:CHUNK_PREVIEW_CHARS])}…</td></tr>"
        for c in chunked.chunks
    )
    header = (
        "<tr><th>#</th><th>tokens</th><th>id</th><th>headings</th>"
        "<th>pages</th><th>starts with</th></tr>"
    )
    return f"<h2>Chunks</h2>{summary}<table>{header}{rows}</table>"


def _render(
    parsed: ParsedDocument | None = None,
    chunked: ChunkedDocument | None = None,
    *,
    max_tokens: int = CHUNK_MAX_TOKENS,
    error: str = "",
) -> str:
    body = _form(max_tokens)
    if error:
        body += f'<p class="stat">{escape(error)}</p>'
    if parsed is not None:
        body += _parse_summary(parsed) + _markdown_block(parsed)
    if chunked is not None:
        body += _chunk_block(chunked, max_tokens)
    return page("parsing probe", body)


# --- Routes ---------------------------------------------------------------


@router.get("/parse", response_class=HTMLResponse)
def parse_page() -> str:
    return _render()


@router.post("/parse", response_class=HTMLResponse)
def parse_submit(
    upload: UploadFile = File(...),
    max_tokens: int = Form(CHUNK_MAX_TOKENS),
) -> str:
    # Parsers read from a path and pick the format from the suffix, so the
    # temporary copy keeps the original name.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / (upload.filename or "upload")
        with path.open("wb") as out:
            shutil.copyfileobj(upload.file, out)

        try:
            parsed = parse(path)
        except ParserError as exc:
            return _render(max_tokens=max_tokens, error=str(exc))

        try:
            chunked = chunk(parsed, max_tokens=max_tokens)
        except ChunkerError as exc:
            # Parsing succeeded, so show the Markdown with the chunking error.
            return _render(parsed, max_tokens=max_tokens, error=str(exc))

        return _render(parsed, chunked, max_tokens=max_tokens)
