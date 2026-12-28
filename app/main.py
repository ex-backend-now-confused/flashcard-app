"""Turn a document into flashcards. Currently a stub that returns fixed cards.

WHY THIS EXISTS AS A STUB

This is the skeleton of a deployed app, built before any of the logic. The
endpoint, the page and the deployment are real; what comes back is hard-coded.

The point is to find out what deployment costs before anything depends on it,
and to have a public URL from day one. Every feature after this is migrated in
behind an endpoint that already works and is already live, so no feature is
ever tested only on a laptop.

The extraction logic is being migrated from flashcard-extractor, one piece at a
time, in the order recorded in MIGRATION.md.
"""

from __future__ import annotations

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from schema import L1Card

app = FastAPI(title="flashcard-app", version="0.1.0")


class Extraction(BaseModel):
    """What the endpoint returns.

    `stub` is part of the response on purpose: anything calling this can tell
    whether it got real work or placeholder text, and it stops being true by
    changing one line rather than by remembering to.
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


@app.get("/health")
def health() -> dict:
    """Liveness, for the host's health check."""
    return {"status": "ok", "stub": True}


@app.post("/extract", response_model=Extraction)
def extract_endpoint(text: str = Form(...)) -> Extraction:
    """The one endpoint. Its shape is fixed; what sits behind it is not."""
    return extract(text)


_PAGE = """<!doctype html>
<meta charset="utf-8">
<title>flashcard-app</title>
<style>
  body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 42rem; margin: 3rem auto; padding: 0 1rem; }}
  textarea {{ width: 100%; height: 12rem; font: inherit; padding: .5rem; }}
  button {{ font: inherit; padding: .5rem 1rem; margin-top: .5rem; }}
  .note {{ background: #fff6d8; border: 1px solid #e0cc84; padding: .75rem; border-radius: 4px; }}
  .card {{ border: 1px solid #ddd; border-radius: 4px; padding: .75rem; margin: .75rem 0; }}
  .q {{ font-weight: 600; }}
</style>
<h1>flashcard-app</h1>
<p class="note"><strong>This is a stub.</strong> The page, the endpoint and the
deployment are real. The cards are hard-coded — the extraction logic is being
migrated in one piece at a time.</p>
<form method="post" action="/">
  <label for="text">Paste some text:</label>
  <textarea id="text" name="text" placeholder="Anything. It is ignored for now."></textarea>
  <button type="submit">Make cards</button>
</form>
{results}
"""


def _render(result: Extraction | None) -> str:
    if result is None:
        return _PAGE.format(results="")
    cards = "".join(
        f'<div class="card"><div class="q">{c.question}</div><div>{c.answer.brief}</div></div>'
        for c in result.cards
    )
    banner = "<p><em>stub output</em></p>" if result.stub else ""
    return _PAGE.format(results=f"<h2>{len(result.cards)} cards</h2>{banner}{cards}")


@app.get("/", response_class=HTMLResponse)
def page() -> str:
    return _render(None)


@app.post("/", response_class=HTMLResponse)
def page_submit(text: str = Form(...)) -> str:
    return _render(extract(text))
