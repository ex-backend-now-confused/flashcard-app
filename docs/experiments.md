# Experiments from the first version, and what they showed

The original `flashcard-extractor` was built before I knew what already
existed, so several things were tried from scratch. **The implementations are
not carried over — git history in that repo keeps them.** What has value is the
result, so it is recorded here.

## Chunk size comparison

Compared chunk counts across several `chunk_size` values to pick one.

**Result:** produced a single setting, which is what the production chunker
uses. The harness had no further job once it had answered.

## Five boundary-detection strategies

Five hand-rolled approaches to finding where a document should be split.

**Result:** the eval chose one. ⭐ **Five surviving files would have been a
worse answer than one and a sentence.**

## DIY VLM PDF chunker

Render each PDF page to an image, ask a vision model to transcribe it as
markdown with real headings, then reuse the ordinary markdown path.

**Result:** it worked, and `partition_pdf` does the same job without a model
call per page. ⭐ **The idea was sound and the economics were not** — a
per-page model call is slow and costs money on every document, to produce
something a layout parser produces for free.

⚠ **Worth revisiting only for documents where layout parsers genuinely fail**
— scans, heavy tables, unusual layouts. That is a measurable question, not a
preference.

## Synthetic chaptering for headingless sources

Give a headingless source (a YouTube transcript) synthetic headings so it can
be split like any other markdown document, with an LLM judge to score the
headings.

**Result:** works, and is **deferred rather than dropped** — a real feature
that is not needed for v1, which takes pasted text and uploaded files.
