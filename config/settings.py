"""Project settings: values chosen once and read from several places.

Values only. The labels they use are in config/density.py; the rules about
what they are allowed to be are in config/validation.py, which runs when the
package is imported. Where a value was chosen by measurement or is still
unsettled, docs/open-questions.md has the detail.
"""

from __future__ import annotations

from config.density import Density

# --- Models ---------------------------------------------------------------

EXTRACTION_MODEL = "gpt-4.1-mini"

# Which adapter serves EXTRACTION_MODEL: openai | local.
LLM_PROVIDER = "openai"

# The most repeatable reply the provider will give. Not determinism.
LLM_TEMPERATURE = 0.0

# Retries on transient failures: rate limits, timeouts.
LLM_MAX_RETRIES = 3

# Seconds one call may take. Without it a request can hang, and so can each
# retry.
LLM_TIMEOUT_SECONDS = 60

# Chunks extracted at once. I/O-bound, so throughput rises with threads until
# the provider's rate limit. Measured: 8 workers 35s, 20 workers 16-20s,
# 30 workers 14s, which is one call's latency and the floor.
EXTRACTION_WORKERS = 20

# Whose tokenizer counts text length. Models split text differently, so a
# count only holds for the model it was counted with.
TOKENIZER_MODEL = "gpt-4o-mini"

# --- Parsing --------------------------------------------------------------

# OCR reads text out of pixels: needed for photos and scans, skipped for
# files that store their text as text.
PARSE_WITH_OCR = True

# Keep tables as rows and cells instead of a run of words.
PARSE_TABLE_STRUCTURE = True

# --- OCR ------------------------------------------------------------------

# The torch backend loads legacy .pth pickles that PyTorch 2.6+ rejects.
OCR_BACKEND = "onnxruntime"

# tiny | small | medium. Bigger reads messier images and costs more time.
OCR_MODEL_SIZE = "small"

# Languages to recognise, as BCP-47 codes.
OCR_LANGUAGES = ["en"]

# --- Chunking -------------------------------------------------------------

# Largest chunk, counted with TOKENIZER_MODEL's tokenizer, so a chunk that
# fits here fits the extraction prompt.
CHUNK_MAX_TOKENS = 1024

# Merge undersized sections with their siblings under the same parent.
CHUNK_MERGE_PEERS = True

# Below this a chunk is folded into its neighbour. Fragments with no heading
# above them survive CHUNK_MERGE_PEERS, which only merges siblings.
CHUNK_MIN_TOKENS = 50

# A chunk ending inside an unclosed code fence is merged forward until the
# fence closes, so a code block is not split in half. The merged chunk may
# exceed CHUNK_MAX_TOKENS by up to this multiple before merging stops.
CHUNK_FENCE_MERGE_LIMIT = 3

# --- Card volume ----------------------------------------------------------

# Cards one chunk may yield. Fewer for L2: a paragraph card is for the ideas
# a cue cannot carry, which are a minority of what a section holds.
# Values: Density.FEW | BALANCED | MORE, or a plain int.
L1_DENSITY: Density | int = Density.BALANCED
L2_DENSITY: Density | int = Density.FEW

# How much text one card is expected to come from. A chunk's ceiling is its
# tokens divided by this, never above the density above and never below 1.
# Higher for L2, whose cards draw on more of the text.
L1_TOKENS_PER_CARD = 100
L2_TOKENS_PER_CARD = 150
