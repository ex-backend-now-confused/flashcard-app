"""What a builder produces and the extractor sends."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Prompt:
    """The two messages for one extraction call.

    `version` identifies the wording, so a measured result can be attributed
    to the prompt that produced it. It changes once per committed change to
    the prompt, not once per edit while arriving at one.
    """

    system: str
    user: str
    version: str
