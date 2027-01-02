# Low-level design

Each package: what it contains, what it guarantees, and the decisions inside
it. `high-level-design.md` has the shape of the whole; `open-questions.md`
has the values chosen without evidence.

Every package follows the same layout — a base class, one file per
implementation, a dispatcher, and a facade in `__init__.py`.

---

## `config/`

| File | Contents |
| --- | --- |
| `settings.py` | values only |
| `density.py` | `Density` (FEW / BALANCED / MORE) and `ceiling_of_cards_for()` |
| `validation.py` | `ConfigError`, `validate()`, the allowed-value sets |

`validate()` runs from `__init__.py`, so an invalid setting raises at import.
`Density` lives apart from both because it is vocabulary: `settings.py` holds
it as a value and `validation.py` checks against it, so it can depend on
neither.

A density may be a `Density` label or a plain int. `ceiling_of_cards_for()`
resolves both.

## `parsing/`

| File | Contents |
| --- | --- |
| `parser_base.py` | `DocumentParser` (ABC), `ParsedDocument`, `ParserError` |
| `markdown_parser.py` | `.md`, `.markdown`, `.txt` |
| `docling_parser.py` | PDF, Office formats, HTML, LaTeX, photos, scans |
| `dispatch_to_parser.py` | `parser_for()`, `parse()`, `supported_suffixes()` |

`DocumentParser` declares `suffixes` and implements `parse()`. `can_parse()`
is concrete on the base and decides by suffix alone.

`parser_for()` walks `PARSERS` in order and the first acceptor wins, so order
is meaningful: `MarkdownParser` is first, which keeps `.md` away from the
model-backed parser.

**`MarkdownParser` still uses Docling**, through a converter restricted to
Markdown. That converter loads no models, and the result is a
`DoclingDocument` like any other, so both parsers return the same type.

**`DoclingParser` builds its converter on first use and caches it per OCR
model size.** Construction is what loads several hundred MB.

Three tiers of cost: Office formats and HTML carry their own structure and
need no model; a PDF stores letters at coordinates and needs a layout model
to recover headings; a photo or scan holds no letters at all and needs OCR
first.

`ParsedDocument.markdown` is a `cached_property` over
`document.export_to_markdown()`, so text is derived once and only if asked
for.

## `chunking/`

| File | Contents |
| --- | --- |
| `chunker_base.py` | `Chunker` (ABC), `Chunk`, `ChunkedDocument`, `ChunkerError`, `content_id()` |
| `hybrid_chunker.py` | `DoclingHybridChunker` |
| `dispatch_to_chunker.py` | `chunker_for()`, `chunk()` |

`DoclingHybridChunker` wraps Docling's `HybridChunker`, which walks to leaf
sections, merges undersized siblings under the same parent, splits oversized
sections, and prefixes each chunk with its heading path.

**Tokens are counted with the extraction model's tokenizer**, so a chunk that
fits the budget fits the prompt. A token count is a property of a tokenizer,
not of the text.

**`Chunk` carries two identifiers.** `index` is its position in the document;
`chunk_id` is a hash of its text. An index shifts when a section is inserted
above; a hash does not, and changes exactly when the chunk's own text does.

**Undersized chunks are merged by `_merge_undersized()`** after Docling
returns. Docling merges only siblings, so a fragment with no heading above it
— a page number, a cell marker — survives as its own chunk and would cost a
full extraction call. The merge is forward by default and backward for a
trailing fragment, with headings and pages unioned, and the count is reported
as `ChunkedDocument.merged`.

**`ChunkedDocument.seconds` is wall-clock.**

**`_close_open_fences()` runs before the undersized merge.** The splitter
treats a code fence as ordinary text, so a long block can be cut in half and
neither half is runnable or explainable. A chunk ending with an odd number of
fences is merged forward until the fence closes, stopping at
`CHUNK_FENCE_MERGE_LIMIT` times the budget so one large block cannot swallow
the document.

### Planned: code-aware chunking and a code track

`HierarchicalChunker` takes a `code_chunking_strategy`, unused today.
`StandardCodeChunkingStrategy` splits a code item by syntax rather than by
token count, with language-aware chunkers for C, Java, JavaScript, Python and
TypeScript. It emits `CodeChunk`s typed `function`, `method`, `class`,
`preamble` or `code_block`, carrying `part_name`, `docstring`, `start_line`,
`end_line`, `end_line_signature` and `sha256`.

One chunk per function, with its name and docstring, is a card unit: "what
does this function do" rather than "what does this section say". That is a
third prompt builder behind `PromptBuilder` and a third entry in the dispatch
dict — levels 1 and 2 are unchanged, because code questions are a different
kind of question rather than a deeper one.

⚠ **Enabling it is not free.** Chunk boundaries, counts and every `chunk_id`
change for any document containing code, so anything measured before it no
longer applies. It also needs a language tag on the fence: an unlabelled
block falls back to one whole-block chunk, and only those five languages have
a real chunker.

⚠ **Chunk size is set by the document's headings, not by `CHUNK_MAX_TOKENS`.**
The budget only splits chunks that exceed it, and a small section merges only
with siblings. One 93 KB document produced the same 66 chunks at a budget of
1024 and of 2048.

## `schema/`

| File | Contents |
| --- | --- |
| `base.py` | `CardBase` — the question side |
| `answer.py` | `L1Answer` (brief), `L2Answer` (brief + explanation) |
| `card.py` | `L1Card`, `L2Card`, and the batch wrappers the model returns |

**The class is the level.** There is no `level` field to set: `L1Card.level`
is a `computed_field` returning 1. It appears in the serialisation schema, so
a UI can read it, and not in the validation schema, so the model is never
asked for it.

`L1Cards` and `L2Cards` are what one extraction call returns. Their `cards`
field carries the description the model reads.

## `llm/`

| File | Contents |
| --- | --- |
| `client_base.py` | `LLMClient` (the port), `LLMError` |
| `llm_result.py` | `Usage`, `Completion` |
| `openai_client.py` | `OpenAIClient` |
| `local_client.py` | `LocalModelClient` — declared, not implemented |
| `dispatch_to_client.py` | `client_for()` |

One method carries the contract: `structured(system, user, schema)` returns
an instance of `schema` with the tokens it cost.

**`OpenAIClient` uses `with_structured_output(method="json_schema")`**, which
the provider enforces: a reply either matches the schema or the call fails.
`include_raw=True` because the raw message is the only place usage is
reported.

**Every failure becomes `LLMError`**, so callers never see a vendor
exception.

**A request timeout is set as well as retries.** Retries alone let a hung
request hang once per attempt.

**Called from several threads at once.** The runnable is built per call and
holds no state; the client underneath wraps an HTTP client built for
concurrent use.

⚠ **The local adapter will not offer the same guarantee.** A local model
constrains output with a grammar rather than provider enforcement, and that
difference appears as a parse failure rather than as a worse card.

## `extraction/`

| File | Contents |
| --- | --- |
| `prompt.py` | `Prompt` — system, user, version |
| `prompt_builder_base.py` | `PromptBuilder` (ABC), the objective, the shared DO and DO NOT rules, the rejected examples |
| `l1_prompt_builder.py` | one fact per card, answered in a line or two |
| `l2_prompt_builder.py` | an idea that needs a paragraph |
| `dispatch_to_builder.py` | `builder_for(level)` |
| `card_extractor.py` | `CardExtractor`, `ExtractedCards`, `ExtractionError` |
| `dedup.py` | `card_id()`, `dedup()` |

**The prompt is an objective, a DO list, a DO NOT list, the ceiling, and
rejected examples.** Shared rules are in the base; a level adds its own
through `card_generation_do_rules()` and `card_generation_dont_rules()`.

**Rules live in prompt text, not in `Field(description=...)`.** Field
descriptions guide type and shape and do not hold behavioural constraints.

**The ceiling is proportional to chunk size**:
`max(1, min(configured, tokens // tokens_per_card))`. A flat ceiling asks a
two-sentence chunk for as many cards as a full section. Never below 1, so any
chunk may produce a card; the rules still allow an empty list.

**The user message is `chunk.text` alone** — it already opens with the
heading path.

**`Prompt.version` changes once per committed change to the wording**, so a
measured result can be attributed to what produced it.

**`from_chunks()` runs calls in a thread pool and `pool.map` yields in input
order**, so card order does not change between runs. `ExtractedCards.seconds`
is wall-clock.

**Cards are deduplicated on a hash of question and topic**, lowercased and
whitespace-collapsed. Each call is blind to the others, so the prompt rule
against duplicates holds within a call and cannot hold across them.

**Not built, deliberately:** caching and per-document concurrency limits.
`MIGRATION.md` records both with the trigger that should add them.

## `app/`

| File | Contents |
| --- | --- |
| `main.py` | the app, the lifespan, router registration |
| `views.py` | one stylesheet, `page()`, `plural()` |
| `warmup.py` | model download on a thread at startup |
| `routes/cards.py` | `/` — upload, levels, cards |
| `routes/parse.py` | `/parse` — Markdown and chunks, with an adjustable budget |
| `routes/health.py` | `/health` — liveness and warm-up state |

`main.py` holds no request logic. Each route module exposes an `APIRouter`.

**`warmup.py` imports Docling on the main thread before starting its
thread.** `docling_core` imports itself circularly: correct on one thread,
and an `ImportError` for a partially initialised module when two race.

**The warm-up parses a one-page PDF after downloading.** Downloading puts
models on disk; the first parse loads them into memory. Doing it at startup
moves that cost off the first request.

**A warm-up failure is not fatal** — the state becomes `failed`, `/health`
reports it, and the application still serves.

**`page()` builds HTML by concatenation**, not `str.format`, which would need
every CSS brace doubled.

`/parse` exists to show the stages before the model: when a card is wrong, it
says whether the problem happened before the model was involved.

## `eval/`

`interval.py` — the Wilson score interval, and a CLI that prints one. Gating
compares a target against the end of the interval that makes the system look
worse, because a claim that only holds at the flattering end is not
supported.

Nothing else is built. The checks the suite needs are listed in
`MIGRATION.md`.
