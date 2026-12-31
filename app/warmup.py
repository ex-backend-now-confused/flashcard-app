"""Fetch the model files the parser needs, in a thread, at startup.

Two things download from the network the first time they are asked for: the
tiktoken encoding table, and Docling's layout and table models. Left alone,
both downloads happen inside whichever request needs them first, which makes
that one request minutes slower than the rest.

Starting them at startup moves the wait off the first request, as long as the
container has been up for a little while before one arrives.

The cost of doing it here rather than at build time: the files live in the
container's own disk, so every restart downloads them again. That is the right
trade when restarts are rare and the image is deployed often; reverse it by
moving these calls into a RUN step in the Dockerfile.

A thread rather than a task, because both calls are blocking and would hold
the event loop. Daemon, so a shutdown mid-download does not hang.
"""

from __future__ import annotations

import logging
import threading
import time
from pathlib import Path

log = logging.getLogger(__name__)

# The warm-up thread writes this and request handlers read it, so every
# access goes through the lock.
_lock = threading.Lock()
_state: dict[str, object] = {"status": "cold", "seconds": None, "error": None}


def status() -> dict:
    """What the warm-up is doing: cold, warming, warm, or failed."""
    with _lock:
        return dict(_state)  # a copy, so the caller cannot see a half-written update


def _set(**fields: object) -> None:
    """Change some fields of the state, leaving the rest alone."""
    with _lock:
        _state.update(fields)


def _warm() -> None:
    """The whole job. Runs in the thread that start() creates."""
    from config import OCR_BACKEND, OCR_LANGUAGES, OCR_MODEL_SIZE, TOKENIZER_MODEL

    started = time.perf_counter()
    _set(status="warming", error=None)
    try:
        # Imported here rather than at the top: these pull in large packages,
        # and this module is imported while the app is still starting.
        import tiktoken

        # Asking for the encoding is what downloads it.
        tiktoken.encoding_for_model(TOKENIZER_MODEL)
        log.info("warmup: tokenizer ready")

        from docling.utils.model_downloader import download_models

        # Only the models the pipeline actually runs: layout, tables, OCR.
        # Code-formula, picture-classifier and form-field models are 643 MB
        # for enrichment steps that PdfPipelineOptions leaves off.
        #
        # rapidocr_models names one backend; the default fetches every
        # backend's copy of the same weights.
        download_models(
            with_layout=True,
            with_tableformer=True,
            with_code_formula=False,
            with_picture_classifier=False,
            with_form_field_classifier=False,
            with_rapidocr=True,
            rapidocr_models=[f"{OCR_BACKEND}:{lang}" for lang in OCR_LANGUAGES],
            rapidocr_model_size=OCR_MODEL_SIZE,
        )
        log.info("warmup: parser models ready")

        # Downloading only puts the models on disk. They are loaded into
        # memory by the first parse, which takes about a minute. Parsing a
        # one-page PDF here moves that cost into startup.
        #
        # It has to go through parsing.parse(), because the converter is
        # cached on the DoclingParser instance the registry holds. Warming a
        # different instance would load the models into an object that is
        # then thrown away.
        from parsing import parse

        parse(Path(__file__).parent / "assets" / "warmup.pdf")
        log.info("warmup: parser loaded")

        _set(status="warm", seconds=round(time.perf_counter() - started, 1))
    except Exception as exc:
        # A failure here is not fatal. Whatever did not download will be
        # fetched by the request that needs it, slowly. Catching everything is
        # deliberate: an exception in a thread would otherwise be printed and
        # lost, leaving the state stuck on "warming".
        log.warning("warmup failed: %s", exc)
        _set(
            status="failed",
            seconds=round(time.perf_counter() - started, 1),
            error=f"{type(exc).__name__}: {exc}",
        )


def _import_parser_packages() -> None:
    """Import docling once, on this thread, before any other thread can.

    docling_core imports itself circularly. That resolves correctly when one
    thread does it, and raises ImportError for a partially initialised module
    when two threads do it at the same time. Doing it here, before the server
    accepts requests, means every later import is a sys.modules lookup.
    """
    import docling.datamodel.base_models  # noqa: F401
    import docling.document_converter  # noqa: F401
    import docling_core.transforms.chunker.hybrid_chunker  # noqa: F401


def start() -> None:
    """Import what the parsers need, then download their models in a thread."""
    _import_parser_packages()
    # daemon=True lets the process exit without waiting for a download.
    threading.Thread(target=_warm, name="warmup", daemon=True).start()
