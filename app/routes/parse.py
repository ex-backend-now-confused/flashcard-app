"""The parsing probe: upload a file, see the Markdown it becomes.

Nothing feeds into the card flow yet. This exists to measure what the parsers
cost on the deployed instance rather than on a laptop.
"""

from __future__ import annotations

import shutil
import tempfile
from html import escape
from pathlib import Path

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import HTMLResponse

from app.views import page
from parsing import ParsedDocument, ParserError, parse, supported_suffixes

router = APIRouter()

PREVIEW_CHARS = 4000


def _form() -> str:
    return (
        "<p>Upload a document and see the Markdown it becomes. Nothing is stored "
        "and no cards are made.</p>"
        f"<p>Accepted: {', '.join(supported_suffixes())}. PDFs and photos take "
        "longer: neither holds headings, so a model has to recover the structure "
        "first.</p>"
        '<form method="post" action="/parse" enctype="multipart/form-data">'
        '<input type="file" name="upload" required>'
        '<button type="submit">Parse to Markdown</button></form>'
    )


def _render(result: ParsedDocument | None, error: str = "") -> str:
    if error:
        return page("parsing probe", _form() + f'<p class="stat">{escape(error)}</p>')
    if result is None:
        return page("parsing probe", _form())

    summary = (
        f'<p class="stat"><strong>{escape(result.source_name)}</strong> — '
        f"{result.parser} in {result.seconds:.2f}s, "
        f"{len(result.markdown):,} characters of Markdown.</p>"
    )
    body = escape(result.markdown[:PREVIEW_CHARS])
    if len(result.markdown) > PREVIEW_CHARS:
        body += "\n\n[... truncated for display]"
    return page("parsing probe", f"{_form()}{summary}<pre>{body}</pre>")


@router.get("/parse", response_class=HTMLResponse)
def parse_page() -> str:
    return _render(None)


@router.post("/parse", response_class=HTMLResponse)
def parse_submit(upload: UploadFile = File(...)) -> str:
    # Parsers read from a path and pick the format from the suffix, so the
    # temporary copy keeps the original name.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / (upload.filename or "upload")
        with path.open("wb") as out:
            shutil.copyfileobj(upload.file, out)
        try:
            return _render(parse(path))
        except ParserError as exc:
            return _render(None, str(exc))
