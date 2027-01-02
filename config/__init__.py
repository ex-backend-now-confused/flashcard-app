"""Project settings."""

from config.settings import (
    CHUNK_MAX_TOKENS,
    CHUNK_FENCE_MERGE_LIMIT,
    CHUNK_MERGE_PEERS,
    CHUNK_MIN_TOKENS,
    EXTRACTION_MODEL,
    EXTRACTION_WORKERS,
    LLM_MAX_RETRIES,
    LLM_PROVIDER,
    LLM_TIMEOUT_SECONDS,
    LLM_TEMPERATURE,
    L1_DENSITY,
    L1_TOKENS_PER_CARD,
    L2_DENSITY,
    L2_TOKENS_PER_CARD,
    OCR_BACKEND,
    OCR_LANGUAGES,
    OCR_MODEL_SIZE,
    PARSE_TABLE_STRUCTURE,
    PARSE_WITH_OCR,
    TOKENIZER_MODEL,
)
from config.density import Density, ceiling_of_cards_for
from config.validation import ConfigError, validate

validate()

__all__ = [
    "CHUNK_MAX_TOKENS",
    "CHUNK_FENCE_MERGE_LIMIT",
    "CHUNK_MERGE_PEERS",
    "CHUNK_MIN_TOKENS",
    "ConfigError",
    "Density",
    "EXTRACTION_MODEL",
    "EXTRACTION_WORKERS",
    "LLM_MAX_RETRIES",
    "LLM_PROVIDER",
    "LLM_TIMEOUT_SECONDS",
    "LLM_TEMPERATURE",
    "L1_DENSITY",
    "L1_TOKENS_PER_CARD",
    "L2_DENSITY",
    "L2_TOKENS_PER_CARD",
    "OCR_BACKEND",
    "OCR_LANGUAGES",
    "OCR_MODEL_SIZE",
    "PARSE_TABLE_STRUCTURE",
    "PARSE_WITH_OCR",
    "TOKENIZER_MODEL",
    "ceiling_of_cards_for",
    "validate",
]
