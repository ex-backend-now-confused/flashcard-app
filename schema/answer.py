"""Answer models. L1Answer is a recall cue; L2Answer is a cue plus a paragraph."""

from __future__ import annotations

from pydantic import BaseModel, Field


class L1Answer(BaseModel):
    """A recall cue: the whole answer, at cue depth."""

    brief: str = Field(
        description="Dense recall cue; the entire answer in one or two lines."
    )


class L2Answer(BaseModel):
    """A cue plus the paragraph behind it."""

    brief: str = Field(
        description="Dense recall cue, shown first; a compression of the explanation below."
    )
    explanation: str = Field(
        description=(
            "One paragraph covering the mechanism, comparison, or reasoning that the "
            "cue stands in for."
        )
    )
