"""The HTML shell every page is poured into.

One stylesheet and one layout, so pages differ only in their content. Built by
concatenation rather than str.format, which would need every CSS brace doubled.
"""

from __future__ import annotations

from html import escape

_STYLE = """
  body { font: 16px/1.5 system-ui, sans-serif; max-width: 52rem; margin: 3rem auto; padding: 0 1rem; }
  nav { margin-bottom: 2rem; font-size: 14px; }
  nav a { margin-right: 1rem; }
  button, input, textarea { font: inherit; }
  button { padding: .5rem 1rem; margin-top: .5rem; }
  textarea { width: 100%; height: 12rem; padding: .5rem; }
  .note { background: #fff6d8; border: 1px solid #e0cc84; padding: .75rem; border-radius: 4px; }
  .stat { background: #f0f4ff; border: 1px solid #c3d0f0; padding: .75rem; border-radius: 4px; }
  .card { border: 1px solid #ddd; border-radius: 4px; padding: .75rem; margin: .75rem 0; }
  .q { font-weight: 600; }
  pre { white-space: pre-wrap; background: #fafafa; border: 1px solid #ddd; padding: .75rem; font-size: 13px; }
  table { border-collapse: collapse; width: 100%; font-size: 13px; }
  th, td { border: 1px solid #ddd; padding: .35rem .5rem; text-align: left; vertical-align: top; }
  th { background: #f6f6f6; }
  .num { text-align: right; white-space: nowrap; }
"""

_NAV = '<nav><a href="/">cards</a><a href="/parse">parsing probe</a><a href="/health">health</a></nav>'


def plural(count: int, noun: str) -> str:
    """'1 chunk', '2 chunks'. Only for nouns that take a plain -s."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def page(title: str, body: str) -> str:
    """A complete HTML page. `body` is trusted markup; escape() anything from a user."""
    return (
        "<!doctype html>\n"
        '<meta charset="utf-8">\n'
        f"<title>{escape(title)}</title>\n"
        f"<style>{_STYLE}</style>\n"
        f"{_NAV}\n"
        f"<h1>{escape(title)}</h1>\n"
        f"{body}"
    )
