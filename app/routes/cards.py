"""Upload a document, get cards.

Parse, chunk, then one model call per chunk per level. Everything runs
inside the request, so a long document takes a long time — concurrency and
progress reporting are the next two pieces.
"""

from __future__ import annotations

import shutil
import tempfile
from html import escape
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import HTMLResponse

from app.views import page, plural
from chunking import ChunkerError, chunk
from extraction import CardExtractor, ExtractionError, dedup
from llm import client_for
from parsing import ParserError, parse, supported_suffixes
from schema import CardBase

router = APIRouter()


# --- Work -----------------------------------------------------------------


def make_cards(path: Path, levels: list[int]) -> tuple[list[CardBase], str]:
    """Cards from one file, at the chosen levels. Returns cards and a summary."""
    chunks = chunk(parse(path)).chunks
    if not chunks:
        return [], "Nothing to extract: this file has no text."

    client = client_for()
    cards: list[CardBase] = []
    tokens_in = tokens_out = 0
    seconds = 0.0
    for level in levels:
        extracted = CardExtractor(client, level).from_chunks(chunks)
        cards.extend(extracted.cards)
        tokens_in += extracted.input_tokens
        tokens_out += extracted.output_tokens
        seconds += extracted.seconds

    cards, duplicates = dedup(cards)
    summary = (
        f"{plural(len(cards), 'card')} from {plural(len(chunks), 'chunk')}, "
        f"level{'s' if len(levels) > 1 else ''} {' and '.join(map(str, levels))}, "
        f"in {seconds:.0f}s. {tokens_in:,} tokens in, {tokens_out:,} out"
        + (f", {duplicates} duplicates removed" if duplicates else "")
        + "."
    )
    return cards, summary


# --- Rendering ------------------------------------------------------------


def _form(levels: list[int]) -> str:
    checked = lambda n: " checked" if n in levels else ""  # noqa: E731
    return (
        "<p>Upload a document and get flashcards. Level 1 is a question and a "
        "one-line answer; level 2 adds a paragraph. Nothing is stored.</p>"
        f"<p>Accepted: {', '.join(supported_suffixes())}.</p>"
        '<form method="post" action="/" enctype="multipart/form-data">'
        '<input type="file" name="upload" required>'
        f'<label><input type="checkbox" name="levels" value="1"{checked(1)}> level 1</label> '
        f'<label><input type="checkbox" name="levels" value="2"{checked(2)}> level 2</label>'
        "<button type=\"submit\">Make cards</button></form>"
        "<p class=\"note\">A long document means one model call per chunk per "
        "level, one after another. Expect to wait.</p>"
    )


def _card_html(card: CardBase) -> str:
    answer = escape(card.answer.brief)
    explanation = getattr(card.answer, "explanation", None)
    if explanation:
        answer += f"<p>{escape(explanation)}</p>"
    return (
        f'<div class="card"><div class="q">L{card.level} · {escape(card.question)}</div>'
        f"<div>{answer}</div></div>"
    )


def _render(
    cards: list[CardBase] | None = None,
    summary: str = "",
    error: str = "",
    levels: list[int] | None = None,
) -> str:
    body = _form(levels or [1])
    if error:
        body += f'<p class="stat">{escape(error)}</p>'
    if summary:
        body += f'<p class="stat">{escape(summary)}</p>'
    if cards:
        body += "".join(_card_html(c) for c in cards)
    return page("flashcard-app", body)


# --- Routes ---------------------------------------------------------------


@router.get("/", response_class=HTMLResponse)
def cards_page() -> str:
    return _render()


@router.post("/", response_class=HTMLResponse)
def cards_submit(
    upload: UploadFile = File(...),
    levels: list[int] = Form([]),  # no box ticked sends nothing
) -> str:
    if not levels:
        return _render(error="Choose at least one level.", levels=levels)

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / (upload.filename or "upload")
        with path.open("wb") as out:
            shutil.copyfileobj(upload.file, out)
        try:
            cards, summary = make_cards(path, levels)
        except (ParserError, ChunkerError, ExtractionError) as exc:
            return _render(error=str(exc), levels=levels)
        except Exception as exc:  # an unexpected failure is still a page, not a 500
            return _render(error=f"{type(exc).__name__}: {exc}", levels=levels)
        return _render(cards, summary, levels=levels)
