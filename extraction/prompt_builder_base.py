"""The shape of a prompt builder, and the rules both levels obey.

Rules live in the prompt text, not in Field(description=...): field
descriptions guide type and shape, and do not hold behavioural constraints.

The prompt is an objective, then a DO list, then a DO NOT list. One
instruction per line, stated plainly.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from chunking import Chunk
from extraction.prompt import Prompt

CARD_WRITING_OBJECTIVE = """\
Generate flashcards — a question and its answer — for learning the topics,
concepts and explanations contained in the text you are given. Some text
teaches nothing and produces no cards."""

SHARED_DO_RULES_FOR_CARDS = [
    "Ask about the subject the text teaches: its ideas, mechanisms, definitions, comparisons and reasons.",
    "Base every card on what the text actually says.",
    "Write each card so that someone who has never read this text can understand the question and learn from the answer.",
    "Make each card add something the other cards do not.",
    "Return an empty list when the text contains nothing to learn.",
]

SHARED_DONT_RULES_FOR_CARDS = [
    "Do not ask about the document itself: its title, purpose, length, reading time, author or audience.",
    "Do not ask about how the text is organised: its sections, headings, numbering, order, or what other parts of it contain.",
    "Do not write a question whose answer is a file name, a link, a path or a pointer to another document.",
    "Do not state anything the text does not say.",
    "Do not write two cards that test the same fact in different words.",
]

# Real questions from a run, kept as a category of mistake. Only rejected
# ones: accepted examples were copied into the output word for word.
REJECTED_QUESTION_EXAMPLES = """\
Questions like these are wrong:

- "What is the estimated reading time for the MCP document?"
- "Where can one find the status of what is built for MCP?"
- "What is the purpose of the document titled 'MCP — end to end'?"
- "How does the MCP document handle technical terms and jargon?"

Each asks about the document rather than about the subject it explains."""


def _bullets(lines: list[str]) -> str:
    return "\n".join(f"- {line}" for line in lines)


class PromptBuilder(ABC):
    """Builds the prompt for one card level."""

    level: int
    version: str
    ceiling: int
    tokens_per_card: int

    @property
    @abstractmethod
    def schema(self) -> type:
        """The batch model the reply is parsed into."""

    @abstractmethod
    def card_generation_do_rules(self) -> list[str]:
        """What this level asks for, beyond SHARED_DO_RULES_FOR_CARDS."""

    @abstractmethod
    def card_generation_dont_rules(self) -> list[str]:
        """What this level forbids, beyond SHARED_DONT_RULES_FOR_CARDS."""

    def ceiling_for(self, chunk: Chunk) -> int:
        """Cards this chunk may yield: its size, capped by the configured level.

        A flat ceiling asks a two-sentence chunk for as many cards as a full
        section, and the gap gets filled with whatever the text has —
        usually its headings and its own structure.

        Never below 1, so every chunk may produce a card. It is still a
        ceiling: the shared rules allow an empty list when a chunk holds
        nothing worth a card.
        """
        return max(1, min(self.ceiling, chunk.tokens // self.tokens_per_card))

    def build(self, chunk: Chunk) -> Prompt:
        """Assemble the two messages for this chunk."""
        allowed = self.ceiling_for(chunk)
        system = (
            f"{CARD_WRITING_OBJECTIVE}\n\n"
            f"DO:\n{_bullets(SHARED_DO_RULES_FOR_CARDS + self.card_generation_do_rules())}\n\n"
            f"DO NOT:\n{_bullets(SHARED_DONT_RULES_FOR_CARDS + self.card_generation_dont_rules())}\n\n"
            f"Write at most {allowed} cards, and fewer when the text "
            f"supports fewer.\n\n"
            f"{REJECTED_QUESTION_EXAMPLES}"
        )
        # chunk.text already opens with its heading path.
        return Prompt(system=system, user=chunk.text, version=self.version)
