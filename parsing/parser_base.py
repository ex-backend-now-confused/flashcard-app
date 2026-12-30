"""What every parser is and what it returns.

A parser takes one file and gives back a parsed document. Nothing here splits
text, counts tokens, or calls a model.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # only needed for the type hint, not at runtime
    from docling_core.types.doc import DoclingDocument


@dataclass
class ParsedDocument:
    """One parsed file.

    `document` keeps the headings and tables the parser found. `markdown` is
    written out from it on request, so a caller that only wants text can have
    it without the document being parsed twice.
    """

    source_name: str  # the file's own name, e.g. "week3.pdf"
    document: "DoclingDocument"
    parser: str  # which parser produced it
    seconds: float

    @cached_property
    def markdown(self) -> str:
        """The document written out as Markdown."""
        return self.document.export_to_markdown()


class ParserError(Exception):
    """A file could not be parsed. The message is meant for a person to read."""


class DocumentParser(ABC):
    """Base class: one file in, a parsed document out.

    A subclass lists the file suffixes it handles and implements parse().
    """

    #: Lower-case suffixes this parser accepts, each with its dot.
    suffixes: frozenset[str] = frozenset()

    @property
    def name(self) -> str:
        """Goes into ParsedDocument.parser, so a result says what produced it."""
        return type(self).__name__

    def can_parse(self, path: str | Path) -> bool:
        """Whether this parser handles the file, decided by suffix alone."""
        return Path(path).suffix.lower() in self.suffixes

    @abstractmethod
    def parse(self, path: str | Path) -> ParsedDocument:
        """Read the file. Raises ParserError if it cannot be read."""
