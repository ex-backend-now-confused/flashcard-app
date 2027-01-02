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

### Card quality — what is wrong, what was tried, what is left

⚠ **The defect:** cards about the document rather than its subject — reading
time, file names, "the purpose of the document titled…", how the writing is
organised. ⭐ **Grounded, accurate, answerable, and useless.** A grounding
check scores them correct, so the measurement that exists cannot see them.

**What was tried, all on the same 10 chunks, measured as cards per chunk:**

| change to the prompt | per chunk |
| --- | --- |
| the ceiling stated as "write at most N cards" | 9.1 |
| "write each card for someone who never sees this document" | 8.7 |
| "no questions about the document itself or its structure" | 8.3 |
| the role amended, plus four rejected examples with reasons and three accepted | 7.8 |

⚠ **None of it moved the defect.** The same input produced 21 to 26 cards on
repeat runs, so a drift from 9.1 to 7.8 is inside the noise, and
document-specific questions were still present in every version. **Four
wordings of a behavioural constraint changed nothing measurable**, which is
the third time this has happened after the field-description finding and the
injection study.

⚠ **The few-shot attempt failed in its own way:** the model reproduced one of
the accepted examples word for word in its output. Accepted examples were
removed; rejected ones kept, because there is nothing to copy from a
negative.

⭐⭐ **What did work was not a prompt change: 9.1 cards per chunk to 3.5**,
and most of the output became questions about the subject rather than about
the document. Two changes, landed together:

- **A ceiling proportional to chunk size.** Chunks ranged from 74 to 1019
  tokens and every one was given the same ceiling of ten, so a two-sentence
  chunk was asked for ten cards and filled the gap with what it had — its
  own headings and structure. `L1_TOKENS_PER_CARD` and
  `L2_TOKENS_PER_CARD` scale the ceiling with the text available.
- **The heading path was being sent twice.** `Chunk.text` is already
  contextualized with it, and the user message prefixed it again — putting
  document structure at the top of the message, twice, while the rules
  asked for no questions about structure.

⚠ **Attribution is unavailable**: both landed in the same run. Given the
size of the move, not worth bisecting.

⚠ **The remaining failure is bounded rather than gone.** A front-matter
chunk still produces a card or two, but its ceiling is now one or two rather
than ten. A filter would catch roughly two cards in thirty-five, which is a
different trade from catching twenty in ninety.

⚠ **The new risk is the opposite one.** 3.5 cards per chunk may be
under-covering, and a missing card leaves no trace in the output. Per-chunk
coverage is the measure that would see it, and it should come before the
divisors are tuned again.

**Still to try, in this order, cheapest first:**

1. ☑ **Few-shot with real rejects** *(done)* — free, rides in the same call.
2. ☐ **A deterministic neutrality filter** — drop cards naming a file path,
   a section or row reference, or "this document / the text". ~20 lines,
   gives `not_neutral` as a count beside `duplicates`, so a prompt change
   can be judged by a number instead of by reading ten cards. ⚠ Will miss
   "What is the estimated reading time?", which names nothing.
3. ☐ **An LLM judge for neutrality** — catches what rules miss, costs a call
   per card, and needs its own TPR/TNR against my labels before it is
   trusted, like the grounding judge.

⭐ **Chain-of-thought was considered and rejected:** the output is a schema
with no field for reasoning, so it needs a scratchpad or a second call — and
the failure is not a reasoning failure. Structured prompting likewise: the
prompt is twelve lines, nothing is getting lost in it.

### A code track, separate from levels 1 and 2

Cards about code, fed by code-aware chunks. Docling's
`code_chunking_strategy` splits a code block by syntax and returns one chunk
per function or class with its name and docstring. ⭐ **That is a card unit
levels 1 and 2 cannot express** — a question about a function is not a
shallower or deeper version of a question about prose.

⚠ **Not a revival of L3.** L3 was a synthesis card that happened to carry
code fences. This is a separate track with its own prompt builder, fed by
different chunks.

⚠ **Turning the strategy on changes every `chunk_id` for documents
containing code**, so it invalidates earlier measurements and wants a
before/after rather than a quiet switch.

⭐⭐ **Measured on the motivating document** — a 93 KB technical write-up on
the Model Context Protocol, 66 chunks: **48 of them contain a code fence,
73%.** On material like this the code track is not an occasional case, it is
most of the document. Every one of those blocks currently becomes a prose
question about what the code illustrates, and never a question about the
code itself.

☑ **Already in place:** `_close_open_fences()` stops a block being split in
half, which holds whether or not the code track is ever built. ⚠ **It
changed nothing on that document** — 66 chunks before and after, no split
fences, so it is insurance against documents where the splitter does cut a
block, not a repair.

### Dedup catches exact repeats only

`card_id` is a hash of question and topic, so it never collides on two cards
that say the same thing in different words. A 66-chunk document removed
zero. Real deduplication needs embeddings or a judge.

### Card checks the eval suite needs

Beyond the two metrics above. None built.

- **Neutral** — the card teaches the subject, not the document. The defect
  above, as a number.
- **Self-contained** — answerable by someone who has not read the source.
- **Readable** — a question that is one question, an answer that answers it.
- **Coverage of the section** — do the cards from one chunk cover what that
  chunk is about, or one corner of it?
- **Level correct** — an L2 card needs its paragraph; an L1 answer is not a
  truncated paragraph.
- **Duplicate across chunks** — already handled by `card_id`, but the count
  is worth tracking as a signal about chunk overlap.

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
