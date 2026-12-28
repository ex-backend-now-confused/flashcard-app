"""CardBase: the fields every card shares, without the answer."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class CardBase(BaseModel):
    """The question side of a card, plus the labels that describe it."""

    question: str = Field(
        description="A clear, specific question about exactly one concept from the source text."
    )
    topic: str = Field(
        description="The concept being tested, e.g. 'LCEL pipe syntax' or 'Pydantic Field descriptions'."
    )
    difficulty: Literal["easy", "medium", "hard"] = Field(
        description="easy = recall a definition; medium = explain a mechanism; hard = compare/apply/debug."
    )
    grading_type: Literal["factual", "conceptual", "code", "comparison"] = Field(
        description=(
            "What a correct answer has to look like, which decides how it is scored. "
            "factual = one correct fact, checkable by matching; "
            "conceptual = an explanation of how or why, needs a judge; "
            "code = a working snippet or syntax, checked structurally or by running it; "
            "comparison = A vs B, so a correct answer has to cover both sides."
        )
    )
    card_type: Literal["standard", "interview", "scenario", "tricky"] = Field(
        description=(
            "How the question is framed. Independent of grading_type: the same fact "
            "can be asked in any of these forms. "
            "standard = direct question; "
            "interview = classic interview phrasing; "
            "scenario = situational ('you are building X and Y happens…'); "
            "tricky = a common misconception or edge case."
        )
    )
    hint: Optional[str] = Field(
        default=None,
        description=(
            "One-line nudge shown before the answer. Only include it when it lowers "
            "difficulty without giving the answer away."
        ),
    )
