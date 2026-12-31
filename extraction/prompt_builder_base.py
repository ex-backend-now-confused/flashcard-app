"""The shape of a prompt builder, and the rules both levels obey.

Rules live in the prompt text, not in Field(description=...): field
descriptions guide type and shape, and do not hold behavioural constraints.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from chunking import Chunk
from extraction.prompt import Prompt

# True for every level. Level-specific rules go in the subclass.
SHARED_RULES = """\
- Use only what this text says. Do not add facts from elsewhere.
- One idea per card. No two cards may say the same thing in other words.
- A card's question must be answerable from this text alone.
- Write fewer cards if the text supports fewer. Never pad to the limit."""


class PromptBuilder(ABC):
    """Builds the prompt for one card level."""

    level: int
    version: str
    ceiling: int

    @property
    @abstractmethod
    def schema(self) -> type:
        """The batch model the reply is parsed into."""

    @abstractmethod
    def rules(self) -> str:
        """What this level asks for, beyond SHARED_RULES."""

    def build(self, chunk: Chunk) -> Prompt:
        """Assemble the two messages for this chunk."""
        system = (
            f"You write study flashcards from a passage of text.\n\n"
            f"{SHARED_RULES}\n{self.rules()}\n"
            f"- Write at most {self.ceiling} cards."
        )
        where = " > ".join(chunk.headings) or "(no heading)"
        user = f"Section: {where}\n\n{chunk.text}"
        return Prompt(system=system, user=user, version=self.version)
