"""The card flow: paste text, get cards. Still a stub.

The page, the endpoint and its response shape are real. The cards are
hard-coded until the extractor is migrated.
"""

from __future__ import annotations

from html import escape

from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.views import page
from schema import L1Card

router = APIRouter()


class Extraction(BaseModel):
    """What the endpoint returns.

    `stub` is part of the response so a caller can tell placeholder text from
    real work, and it stops being true by changing one line.
    """

    stub: bool
    cards: list[L1Card]


_STUB_CARDS = [
    L1Card(
        question="What does this app do?",
        topic="flashcard-app",
        difficulty="easy",
        grading_type="factual",
        card_type="standard",
        answer={
            "brief": "Takes a document and returns flashcards. Not yet — this is a stub."
        },
    ),
    L1Card(
        question="Why is it deployed before it works?",
        topic="flashcard-app",
        difficulty="easy",
        grading_type="conceptual",
        card_type="standard",
        answer={
            "brief": (
                "So the deployment is solved while it is small, and every feature "
                "after this is tested on the live link rather than on a laptop."
            )
        },
    ),
]


def extract(text: str) -> Extraction:
    """Document in, cards out. Hard-coded until the extractor is migrated."""
    return Extraction(stub=True, cards=_STUB_CARDS)


_FORM = """<p class="note"><strong>This is a stub.</strong> The page, the endpoint
and the deployment are real. The cards are hard-coded — the extraction logic is
being migrated in one piece at a time.</p>
<form method="post" action="/">
  <label for="text">Paste some text:</label>
  <textarea id="text" name="text" placeholder="Anything. It is ignored for now."></textarea>
  <button type="submit">Make cards</button>
</form>"""


def _render(result: Extraction | None) -> str:
    if result is None:
        return page("flashcard-app", _FORM)
    cards = "".join(
        f'<div class="card"><div class="q">{escape(c.question)}</div>'
        f"<div>{escape(c.answer.brief)}</div></div>"
        for c in result.cards
    )
    banner = "<p><em>stub output</em></p>" if result.stub else ""
    return page(
        "flashcard-app", f"{_FORM}<h2>{len(result.cards)} cards</h2>{banner}{cards}"
    )


@router.get("/", response_class=HTMLResponse)
def cards_page() -> str:
    return _render(None)


@router.post("/", response_class=HTMLResponse)
def cards_submit(text: str = Form(...)) -> str:
    return _render(extract(text))


@router.post("/extract", response_model=Extraction)
def extract_endpoint(text: str = Form(...)) -> Extraction:
    """The JSON endpoint. Its shape is fixed; what sits behind it is not."""
    return extract(text)
