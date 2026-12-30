"""Any document format in, a parsed document out.

    DocumentParser     base class: one file in, a parsed document out
    ParsedDocument     the document, plus .markdown written out from it
    MarkdownParser     files that are already text: .md .markdown .txt
    DoclingParser      PDF, Word, PowerPoint, Excel, HTML, LaTeX
    parse()            picks the parser by suffix and runs it
"""

from parsing.parser_base import DocumentParser, ParsedDocument, ParserError
from parsing.docling_parser import DoclingParser
from parsing.markdown_parser import MarkdownParser
from parsing.dispatch_to_parser import PARSERS, parse, parser_for, supported_suffixes

__all__ = [
    "PARSERS",
    "DoclingParser",
    "DocumentParser",
    "MarkdownParser",
    "ParsedDocument",
    "ParserError",
    "parse",
    "parser_for",
    "supported_suffixes",
]
