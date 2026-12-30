"""Files that are already text: Markdown and plain text."""

from __future__ import annotations

import io
import time
from pathlib import Path

from parsing.parser_base import DocumentParser, ParsedDocument, ParserError


class MarkdownParser(DocumentParser):
    """Reads a text file into a document.

    This uses a converter restricted to Markdown, which loads no models. The
    general parser builds one that can also take PDFs, and building that is
    what loads several hundred MB.

    Plain text is handed over as Markdown. Text with no Markdown in it is
    valid Markdown, so it comes back unchanged.
    """

    suffixes = frozenset({".md", ".markdown", ".txt"})

    def __init__(self) -> None:
        self._converter = None  # built on first use

    def _get_converter(self):
        if self._converter is None:
            from docling.datamodel.base_models import InputFormat
            from docling.document_converter import DocumentConverter

            self._converter = DocumentConverter(allowed_formats=[InputFormat.MD])
        return self._converter

    def parse(self, path: str | Path) -> ParsedDocument:
        from docling.datamodel.base_models import DocumentStream

        path = Path(path)
        started = time.perf_counter()
        try:
            raw = path.read_bytes()
            # The converter picks the format from the name, so a .txt is given
            # a .md name to send it down the Markdown path.
            source = DocumentStream(name=f"{path.stem}.md", stream=io.BytesIO(raw))
            document = self._get_converter().convert(source).document
        except Exception as exc:
            raise ParserError(f"could not read {path.name}: {exc}") from exc

        return ParsedDocument(
            source_name=path.name,
            document=document,
            parser=self.name,
            seconds=time.perf_counter() - started,
        )
