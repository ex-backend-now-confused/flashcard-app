"""Everything that is not already text: PDF, Office formats, photos, scans."""

from __future__ import annotations

import time
from pathlib import Path

from config import (
    OCR_BACKEND,
    OCR_LANGUAGES,
    OCR_MODEL_SIZE,
    PARSE_TABLE_STRUCTURE,
    PARSE_WITH_OCR,
)
from parsing.parser_base import DocumentParser, ParsedDocument, ParserError


class DoclingParser(DocumentParser):
    """Parses a file with Docling. Three tiers of cost:

    - Office formats and HTML record their own structure: no model.
    - PDF stores letters at coordinates and no headings: a layout model
      works out the structure.
    - Photos and scans hold no letters at all: OCR reads them first.

    ocr_model_size overrides the configured default for this parser, so a
    caller that knows the document is a hard one can ask for a bigger model.
    Converters are cached per size, because building one loads its models.
    """

    suffixes = frozenset(
        {
            # structured
            ".docx", ".pptx", ".xlsx", ".html", ".htm", ".tex", ".adoc", ".csv",
            # layout model
            ".pdf",
            # OCR
            ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".gif",
        }
    )

    def __init__(self, ocr_model_size: str | None = None) -> None:
        self.ocr_model_size = ocr_model_size or OCR_MODEL_SIZE
        self._converters: dict[str, object] = {}

    def _get_converter(self, ocr_model_size: str):
        if ocr_model_size not in self._converters:
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.pipeline_options import (
                PdfPipelineOptions,
                RapidOcrOptions,
            )
            from docling.document_converter import DocumentConverter, PdfFormatOption

            pdf = PdfPipelineOptions()
            pdf.do_ocr = PARSE_WITH_OCR
            pdf.do_table_structure = PARSE_TABLE_STRUCTURE
            pdf.ocr_options = RapidOcrOptions(
                backend=OCR_BACKEND,
                model_size=ocr_model_size,
                lang=list(OCR_LANGUAGES),
            )
            self._converters[ocr_model_size] = DocumentConverter(
                format_options={
                    InputFormat.PDF: PdfFormatOption(pipeline_options=pdf),
                    InputFormat.IMAGE: PdfFormatOption(pipeline_options=pdf),
                }
            )
        return self._converters[ocr_model_size]

    def parse(
        self, path: str | Path, *, ocr_model_size: str | None = None
    ) -> ParsedDocument:
        path = Path(path)
        size = ocr_model_size or self.ocr_model_size
        started = time.perf_counter()
        try:
            document = self._get_converter(size).convert(str(path)).document
        except Exception as exc:
            raise ParserError(f"could not parse {path.name}: {exc}") from exc

        return ParsedDocument(
            source_name=path.name,
            document=document,
            parser=self.name,
            seconds=time.perf_counter() - started,
        )
