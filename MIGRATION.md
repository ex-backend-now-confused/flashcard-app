# Migration from `flashcard-extractor`

The original was the first thing I built, before I knew what already existed —
five hand-rolled boundary-detection experiments, chunking written from scratch,
and file boundaries that grew rather than being chosen.

This repo rebuilds it one feature at a time, in an order chosen so that the
safety net arrives before the thing it protects.

## What is in the old repo

45 Python files, about 4,700 lines, eight packages. Read 2026-12-28 and
classified below. ⚠ **This is a first pass from docstrings and file sizes, not
from reading every line** — correct it as the migration proves it wrong.

| Package | Files | What it is |
|---|---|---|
| `schema/` | 4 | Flashcard, the graduated L1/L2/L3 answer model, per-grain extraction models, card identity |
| `loader/` | 7 | Chunking. **One production path and three experiments** |
| `extract/` | 11 | Orchestration, two interchangeable backends, prompt, cache, cost, CLI |
| `grounding/` | 3 | Is this answer supported by the source |
| `validation/` | 2 | Pydantic normalisation |
| `pipeline/` | 2 | Build a deck from a file; near-duplicate check |
| `eval/` | 6 | Wilson intervals, coverage, field accuracy, grounding judge |
| root | 4 | Constants and thin CLI entry points |

## Status

**Migrated** means the code is here and running.
**Understood** means it has been read closely enough to explain and to change
safely, not just moved.

A piece is not done until both are true. Moving code that still works is easy;
knowing why it works is the part that makes the next change safe.

### Carried over

The capability column groups the work by what each piece is responsible for,
so a step can be judged on whether that concern now works, rather than on
whether files were moved.

| Feature | Capability | Source | Migrated | Understood | Notes |
|---|---|---|---|---|---|
| Deployed skeleton | **Engineering practice** | — | ✅ | ✅ | Endpoint, page, Docker Space. Stub output |
| Flashcard schema | **Generation** *(structured output)* | `schema/flashcard.py` | ☐ | ☐ | |
| Answer model, **L1 and L2 only** | **Generation** | `schema/answer.py` | ☐ | ☐ | L3 dropped — see below |
| Card identity | **Engineering practice** *(idempotency)* | `schema/card_identity.py` | ☐ | ☐ | ⚠ Known drift, carried unchanged |
| Validation / normalisation | **Generation** · **Engineering practice** | `validation/` | ☐ | ☐ | Where `Field(description=…)` stops holding behavioural rules |
| Chunking | **Ingestion and parsing** | `loader/chunker_partition.py`, **or Docling** | ☐ | ☐ | ⚠ **Measured, not chosen — see Open decisions** |
| File upload | **Ingestion and parsing** | new, thin | ☐ | ☐ | ☑ In v1. Chunker handles pdf/md/txt already |
| Extraction orchestration | **Generation** · **Control flow** | `extract/extract.py` | ☐ | ☐ | |
| Extraction backend | **Generation** | `extract/extract_langchain.py` | ☐ | ☐ | ☑ LangChain chosen |
| Prompt + generation config | **Generation** | `extract/extract_prompt.py`, `generation_config.py` | ☐ | ☐ | |
| Cost accounting | **Cost control** | `extract/cost.py` | ☐ | ☐ | Needed for cost per request on the page |
| Grounding gate | **Safety** · **Evaluation** | `grounding/grounding.py` | ☐ | ☐ | The per-card verdict to surface |
| Deck building | **Control flow** | `pipeline/build_deck.py` | ☐ | ☐ | 257 lines. What the endpoint calls |
| Eval — Wilson intervals | **Evaluation** | `eval/interval.py` | ☐ | ☐ | **Migrates before any extraction logic: it is the safety net** |
| Eval — coverage, fields, grounding | **Evaluation** | `eval/score_*.py` + gold files | ☐ | ☐ | Own folder. One source file for now |

Two concerns this app does not have yet: **retrieval** (there is no vector
store — a document goes straight to extraction) and **observability** (no
tracing is wired). Both are candidates once the app is doing real work.

### Deliberately dropped

| Dropped                            | Source                                                                                 | Why                                                                                                                                                                                                                                                                                                                                         |
| ---------------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **L3 grain**                       | `schema/grain_schemas.py` (part), `extract/compress.py`, `eval/smoke_l3_codefences.py` | Not needed near-term. ⭐ `compress.py` exists only to shrink oversized L3 groups, so it goes with L3                                                                                                                                                                                                                                         |
| **Fixed-size splitter**            | `loader/split.py`                                                                      | Its own docstring says *"benchmark harness only — production chunking is* `chunk_by_title`*"*. It did its job                                                                                                                                                                                                                               |
| **Chunk-size comparison**          | `loader/chunk_compare.py`                                                              | A Day-1 experiment that produced an answer. The answer is kept; the harness is not                                                                                                                                                                                                                                                          |
| **DIY VLM PDF chunker**            | `loader/chunker_vlm_pdf.py`                                                            | Rendering each page and asking a model to transcribe it, then reusing the markdown path. ⭐ **A real experiment with a real result, superseded by** `partition_pdf`**.** ☑ **Written up in** `docs/experiments.md` **rather than carried as code** — git history in the old repo keeps the implementation, and the finding is what has value |
| **YouTube + synthetic chaptering** | `loader/youtube.py`, `loader/chapter.py`, `eval/eval_chapters.py`                      | ⚠ **Deferred, not dropped** — a real feature, but not v1. v1 is paste text or upload a file                                                                                                                                                                                                                                                 |
| **Content-hash extract cache**     | `extract/cache.py`                                                                     | Built for repeated local re-extraction. ⚠ A web app sees distinct inputs, so the hit rate would be near zero. Revisit if usage says otherwise                                                                                                                                                                                               |
| **Near-duplicate check**           | `pipeline/dedup_check.py`                                                              | Deferred. Useful once a deck accumulates; not on the first request                                                                                                                                                                                                                                                                          |
| **The second extraction backend**  | whichever of `extract_instructor` / `extract_langchain` is not chosen                  | ⭐⭐ **These existed to COMPARE two libraries, which is a finding, not a product feature.** Keeping both in a shipped app would be carrying a benchmark around                                                                                                                                                                                |

### ⚠ Open decisions

| Decision                                                      | Status                                                                                                                                                                                                             |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Extraction backend**                                        | ✅ **LangChain.** Already the vocabulary in the other two repos                                                                                                                                                     |
| **File upload in v1**                                         | ✅ **Yes.** The chunker handles pdf/md/txt already                                                                                                                                                                  |
| **Gold files**                                                | ✅ **Their own folder in this repo**, moved with the eval suite. ☑ **One source file for now** — more only when something needs them                                                                                |
| `card_id` **drift**                                           | ✅ **Carried over unchanged.** `sha1(question|topic)` with `topic` as model-generated free text. ⚠ **Known weakness, left broken on purpose: fixing things while moving them is how a migration becomes a rewrite** |
| ⚠ **Chunker: keep** `unstructured`**, or switch to Docling?** | **OPEN — and the answer is measured, not chosen.** See below                                                                                                                                                       |

#### ⚠⚠ The chunker decision, and why it is not a preference

**Docling** (IBM, MIT) converts pdf / docx / html / pptx to markdown and chunks
with `HybridChunker`. `unstructured` already does the multi-format job here
via `partition_*` → `chunk_by_title`.

**What would actually improve:**

- ⭐ `HybridChunker` **counts TOKENS;** `chunk_by_title` **counts CHARACTERS.** The
downstream is an LLM with a token budget, so token-aware splitting is the
right unit. **This is the strongest argument** and it is a real one.
- Table-structure recovery and layout analysis for PDFs, which start to matter
now that uploads are in v1.

**What probably does not improve, despite the hope:**

- ⚠ **"It will reduce a lot of my code" is unproven.** `unstructured` already
handles every format. Docling replaces the partition-and-chunk part; the rest
of `chunker_partition.py`'s 484 lines is orchestration, headingless handling
and edge cases, and those do not disappear.

**And one cost nobody mentions:**

- ⚠⚠ **Docling ships ML models for layout analysis.** Bigger image, slower cold
start, more memory on a free CPU Space. **Measure it, do not assume it is
free.**

**The output-format argument, which is the strongest one:**

⭐⭐ `unstructured` **returns Element objects — mostly plain text, but tables
arrive as HTML in** `metadata.text_as_html`**. Docling exports markdown.** A single
format is easier to size, chunk and put in a prompt than a mixture, and
markdown has a token count I can reason about. ☑ **Combined with proper PDF
layout parsing out of the box, now that uploads are in v1.**

#### ⚠ How it gets settled — and what my eval suite can and cannot answer

⚠⚠ **Extraction is non-deterministic: the same document does not produce the
same cards twice.** So not every existing metric can compare two chunkers.

| Metric            | Survives card variation?                                                                                | Use it for this?      |
| ----------------- | ------------------------------------------------------------------------------------------------------- | --------------------- |
| `score_coverage`  | ⭐ **Yes** — it asks *is each gold concept covered by SOME card*, which is concept-level, not card-level | ✅ **This is the one** |
| `score_grounding` | ⭐ Yes — it judges whatever cards exist against the source                                               | ✅ Secondary           |
| ⚠ `score_fields`  | **No** — it compares human enum labels to specific cards. Different cards, no matching labels           | ❌ Sits this out       |

> ⭐⭐⭐ **Coverage happens to be exactly the right metric for a chunker
> comparison.** Chunking decides what the extractor SEES. **A worse chunker cuts
> a concept across a boundary, neither half has enough context, and the concept
> goes uncovered** — which shows up in coverage and nowhere else.

☑ **So: same gold file, both chunkers, several runs each against the noise
floor.** The chunker that wins on coverage is the one that ships, and the
margin is recorded here.

⚠ **Published benchmarks exist and disagree** *(one reports Docling 78% vs
unstructured 72% recall@5; another is from a vendor selling a competitor)*.
**None of them used my documents.** ⭐ **Having a gold set is exactly why I do
not need to care what they say.**

## Rule while migrating

Carry the feature over, tick both columns, move on. Ideas for improving
something while it is being moved go in the backlog below, not into the code —
a migration that improves as it goes is a rewrite, and a rewrite misses dates.

## Backlog — ideas noticed while migrating, not acted on

### Deferred from the first extraction build, deliberately

Neither belongs in the version that proves the chain works. Both are real
needs once it does, and both existed in the old repo already.

**1 · Caching extraction results.** Same chunk, same prompt version, same
model gives the same call twice — once while developing, once per re-run of
an eval. ⭐ **The key is already there: `Chunk.chunk_id` is a content hash,**
so a cache key is `chunk_id + prompt version + model`. The old repo did this
in `extract/cache.py` keyed on a hash of the unit text. ⚠ **Trigger: the
first time a document is re-extracted during development.**

**2 · Concurrency across chunks.** Extraction is one call per chunk, run one
after another, and the work is I/O-bound. ⭐ **Measured on the rag-pipeline
benchmark: 10 workers gave about 10x throughput for 2.5% added per-call
latency.** ⚠ **Trigger: the first document whose extraction takes longer
than a person will wait.** ☑ Watch the provider rate limit, which is the
real ceiling rather than the worker count.


### ⭐⭐⭐ Two metrics that would survive non-determinism better than what exists

⚠ **Noticed while deciding how to compare chunkers.** Not built, logged.

**1 · Per-chunk coverage.** For one chunk, generate every L1 and L2 card it
supports, then ask whether that card SET covers what is in the chunk — by
keyword overlap and by an LLM judge.

⭐ **Why it is better than the document-level coverage I have: it removes the
extractor's choices about what is worth a card.** Document-level coverage
conflates "the chunker lost it" with "the extractor did not think it mattered".
**Per-chunk recall separates them**, which is precisely what a chunker
comparison needs.

**2 · Card neutrality.** Does the card teach something, or does it carry
document-specific baggage — *"as described in section 3.2"*, *"the author's
example"* — that is useless once the card is read weeks later, away from the
document it came from?

It is a quality dimension a flashcard has and most generated text does not,
and it is checkable against whether the card is still useful weeks later,
away from the document it came from.

⚠ **Both are enhancements, not migration work.** The rule below applies: logged
here, not built now.

### Known weaknesses carried over on purpose

- `card_id` **drift** — `sha1(question\|topic)` where `topic` is model-generated
free text, so ids move between extractions. Carried over unchanged.
