# High-level design

What the system is, how it is shaped, and the decisions that shape it.
`low-level-design.md` has the detail of each part. `open-questions.md` has
the values chosen without evidence yet.

---

## What it does

A document in, flashcards out. A question with a one-line answer (level 1),
or a question with a cue and a paragraph (level 2).

```
upload → parse → chunk → extract → deduplicate → show
```

Each arrow is a package boundary, and each package does one of those verbs
and nothing else.

| Stage | Package | In | Out |
| --- | --- | --- | --- |
| Parse | `parsing/` | a file of any supported format | `ParsedDocument` |
| Chunk | `chunking/` | `ParsedDocument` | `ChunkedDocument` |
| Extract | `extraction/` | `Chunk` | cards, one model call each |
| Call a model | `llm/` | a prompt and a schema | a parsed instance |
| Define a card | `schema/` | — | `L1Card`, `L2Card` |
| Serve | `app/` | HTTP | HTML |
| Configure | `config/` | — | values, validated at import |

## Deployment

A FastAPI application in a Docker container on a Hugging Face Space, CPU
only. The same container serves the pages and runs the parsing models.

Two consequences that shape the rest of the design:

- **The models run in this process.** Docling's layout, table and OCR models
  are loaded into the container, so the container has to be large enough to
  hold them. A parsing API would cost per call and keep the container small;
  that trade is recorded, not taken.
- **2 vCPU.** Measured against a laptop: the layout model is about 19× slower
  and OCR about 7×. The two do not scale alike, so neither ratio predicts the
  other.

## Decisions

### Deployed empty on day one

The pages, the endpoint and the deployment were real before any logic
existed, and each feature has been added behind an endpoint that was already
live. The alternative — build locally and deploy at the end — leaves
deployment as the last unknown rather than the first.

### Parsing returns a document, not text

`ParsedDocument` carries the parsed `DoclingDocument` and derives Markdown
from it on request. Returning Markdown alone would mean re-parsing it to
recover the heading structure the chunker needs.

### Chunking is deterministic, and that is the point

The same document produces the same chunks every run, and each chunk has an
id that is a hash of its text. Extraction is not deterministic — the same
chunk produces different cards each run — so a stable chunk is what makes a
result attributable. "Did the cards from chunk 7 cover chunk 7?" is
answerable only if chunk 7 is the same text every time.

### A port for the model, not a direct dependency

Extraction depends on `LLMClient`, not on a vendor SDK. Swapping the OpenAI
adapter for a local-model adapter changes one line of wiring and no
extraction code. The two adapters are not alternatives chosen per document;
one is in use at a time, which is why this is a port rather than a strategy.

### Threads, not async

Extraction runs one model call per chunk in a thread pool. The work waits on
the network, so threads are enough, and an async path would mean converting
`LLMClient`, `CardExtractor` and the routes. At this scale the conversion
buys nothing it does not already have.

### Configuration is validated at import

`config/validation.py` runs when the package is imported, so a bad value
stops the application at startup rather than halfway through a document.

## Boundaries

**In scope.** Turning a document into cards, and measuring whether those
cards are any good.

**Not in scope yet.** Storing cards, scheduling review, accounts, and export
to other tools. The application holds nothing between requests.

**Planned: a code track.** Cards about code, separate from levels 1 and 2
rather than mixed into them. Docling can split a code block by syntax rather
than by token count, giving one chunk per function or class with its name and
docstring attached — which is a card unit. `low-level-design.md` has the
detail.

**Known limits.**

- A long document is many sequential model calls, so a large upload can
  exceed what a single HTTP request will hold. The fix is a background job
  with progress, not faster hardware.
- OCR recovers words, not line structure, so code in a screenshot comes back
  as one run-on line.
- Scanned pages need OCR; a PDF that stores its text as text does not.
