"""Project settings: values chosen once and read from several places."""

from __future__ import annotations

# --- Models ---------------------------------------------------------------

EXTRACTION_MODEL = "gpt-4.1-mini"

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
