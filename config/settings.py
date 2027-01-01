"""Project settings: values chosen once and read from several places.

Values only. The labels they use are in config/density.py; the rules about
what they are allowed to be are in config/validation.py, which runs when the
package is imported.
"""

from __future__ import annotations

from config.density import Density

# --- Models ---------------------------------------------------------------

EXTRACTION_MODEL = "gpt-4.1-mini"

# Which adapter serves EXTRACTION_MODEL: openai | local.
LLM_PROVIDER = "openai"

# 0 asks for the most repeatable reply the provider will give. It is not
# determinism; the same prompt can still return different cards.
LLM_TEMPERATURE = 0.0

# Transient failures the SDK retries before giving up: rate limits, timeouts.
LLM_MAX_RETRIES = 3

# Seconds one call may take before it is abandoned. Without this a request
# can hang indefinitely, and each retry hangs again.
LLM_TIMEOUT_SECONDS = 60

# Chunks extracted at the same time. The work is waiting on the network, so
# more threads means more throughput until the provider's rate limit, past
# which the extra threads only produce retries. 1 runs them one at a time.
#
# Measured on 30 chunks: 8 workers 35s, 15 workers 20s, 20 workers 16-20s,
# 30 workers 14s twice. 30 workers runs every chunk at once, so 14s is one
# call's latency and the floor. No rate limit appeared at 30 concurrent
# calls. 20 takes most of the gain and leaves room for a second document
# being extracted at the same time.
EXTRACTION_WORKERS = 20

# Whose tokenizer counts text length. Models split text differently, so a
# count only holds for the model it was counted with.
TOKENIZER_MODEL = "gpt-4o-mini"

# --- Parsing --------------------------------------------------------------

# OCR reads text out of pixels. Needed for photos and scans, skipped for
# files that store their text as text.
PARSE_WITH_OCR = True

# Keep tables as rows and cells instead of a run of words.
PARSE_TABLE_STRUCTURE = True

# --- OCR ------------------------------------------------------------------

# onnxruntime, the library default. The torch backend loads legacy .pth
# pickles that PyTorch 2.6+ rejects under weights_only=True, so OCR fails on
# the first page that needs it.
OCR_BACKEND = "onnxruntime"

# tiny | small | medium — bigger reads messier images better and costs time
# and memory. The default for every document; pass a size to DoclingParser to
# override it for one.
OCR_MODEL_SIZE = "small"

# Languages to recognise, as BCP-47 codes.
OCR_LANGUAGES = ["en"]

# --- Chunking -------------------------------------------------------------

# Largest chunk, counted with TOKENIZER_MODEL's tokenizer, so a chunk that
# fits here fits the extraction prompt.
CHUNK_MAX_TOKENS = 1024

# Merge undersized sections with their siblings under the same parent. Off
# means more, smaller chunks and more extraction calls.
CHUNK_MERGE_PEERS = True

# A chunk below this is folded into its neighbour. Fragments with no heading
# above them - a page number, a cell marker - survive CHUNK_MERGE_PEERS,
# which only merges siblings, and would otherwise each cost one call.
CHUNK_MIN_TOKENS = 50

# --- Card volume ----------------------------------------------------------

# More cues than paragraphs: L1 is one fact per card, L2 is for the facts a
# cue cannot carry. Values: Density.FEW | BALANCED | MORE, or a plain int.
L1_DENSITY: Density | int = Density.MORE
L2_DENSITY: Density | int = Density.BALANCED


