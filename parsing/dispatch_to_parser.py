"""Picking the parser for a file."""

from __future__ import annotations

from pathlib import Path

from parsing.parser_base import DocumentParser, ParsedDocument, ParserError
from parsing.docling_parser import DoclingParser
from parsing.markdown_parser import MarkdownParser

# Order matters: the first parser that accepts the suffix wins. MarkdownParser
# comes first so that .md and .txt never reach the model-backed one.
PARSERS: tuple[DocumentParser, ...] = (MarkdownParser(), DoclingParser())


def supported_suffixes() -> list[str]:
    """Every suffix any parser accepts, sorted. Used to describe the upload."""
    return sorted({s for parser in PARSERS for s in parser.suffixes})


def parser_for(path: str | Path) -> DocumentParser:
    """The parser that handles this file, or ParserError if none does."""
    for parser in PARSERS:
        if parser.can_parse(path):
            return parser
    raise ParserError(
        f"no parser for {Path(path).suffix or 'a file with no suffix'}. "
        f"Supported: {', '.join(supported_suffixes())}"
    )


def parse(path: str | Path) -> ParsedDocument:
    """Parse a file, whatever format it is in."""
    return parser_for(path).parse(path)
