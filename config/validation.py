"""Rules about what the settings may be.

Separate from settings.py so that file stays a list of values. Runs when the
config package is imported, so a wrong value stops the app at startup rather
than halfway through a document.
"""

from __future__ import annotations

from config import settings
from config.density import Density

OCR_BACKENDS = {"onnxruntime", "openvino", "paddle", "torch"}
OCR_MODEL_SIZES = {"tiny", "small", "medium"}
LLM_PROVIDERS = {"openai", "local"}


class ConfigError(ValueError):
    """A setting holds a value it is not allowed to hold."""


def validate() -> None:
    """Check every constrained setting. Raises on the first bad one."""
    _check("EXTRACTION_WORKERS", _positive_int(settings.EXTRACTION_WORKERS), "a positive integer")
    _check("LLM_PROVIDER", settings.LLM_PROVIDER in LLM_PROVIDERS, sorted(LLM_PROVIDERS))
    _check("LLM_TEMPERATURE", 0.0 <= settings.LLM_TEMPERATURE <= 2.0, "between 0 and 2")
    _check("LLM_TIMEOUT_SECONDS", _positive_int(settings.LLM_TIMEOUT_SECONDS), "a positive integer")
    _check("LLM_MAX_RETRIES", isinstance(settings.LLM_MAX_RETRIES, int) and settings.LLM_MAX_RETRIES >= 0, "zero or more")
    _check("OCR_BACKEND", settings.OCR_BACKEND in OCR_BACKENDS, sorted(OCR_BACKENDS))
    _check("OCR_MODEL_SIZE", settings.OCR_MODEL_SIZE in OCR_MODEL_SIZES, sorted(OCR_MODEL_SIZES))
    _check("OCR_LANGUAGES", bool(settings.OCR_LANGUAGES), "at least one language")
    _check("CHUNK_MAX_TOKENS", _positive_int(settings.CHUNK_MAX_TOKENS), "a positive integer")
    _check("CHUNK_MIN_TOKENS", _positive_int(settings.CHUNK_MIN_TOKENS), "a positive integer")
    _check("CHUNK_FENCE_MERGE_LIMIT", _positive_int(settings.CHUNK_FENCE_MERGE_LIMIT), "a positive integer")
    _check("CHUNK_MERGE_PEERS", isinstance(settings.CHUNK_MERGE_PEERS, bool), "true or false")
    _check("L1_TOKENS_PER_CARD", _positive_int(settings.L1_TOKENS_PER_CARD), "a positive integer")
    _check("L2_TOKENS_PER_CARD", _positive_int(settings.L2_TOKENS_PER_CARD), "a positive integer")
    _check("L1_DENSITY", _density(settings.L1_DENSITY), "a Density or a count of 0 or more")
    _check("L2_DENSITY", _density(settings.L2_DENSITY), "a Density or a count of 0 or more")


def _check(name: str, ok: bool, expected: object) -> None:
    """Raise unless ok, naming the setting, what it holds and what it wants."""
    if not ok:
        raise ConfigError(f"{name}={getattr(settings, name)!r}; expected {expected}")


def _positive_int(value: object) -> bool:
    return isinstance(value, int) and value > 0


def _density(value: object) -> bool:
    return isinstance(value, Density) or (isinstance(value, int) and value >= 0)
