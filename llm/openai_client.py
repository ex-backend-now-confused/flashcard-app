"""Adapter: the OpenAI API, reached through LangChain.

Structured output uses method="json_schema", which the provider enforces, so
a reply either matches the schema or the call fails. That guarantee is what
the local adapter cannot offer.

The API key is read from OPENAI_API_KEY by the SDK. It is never a setting,
never logged, and never passed through this code.
"""

from __future__ import annotations

import time
from typing import TypeVar

from pydantic import BaseModel

from config import (
    EXTRACTION_MODEL,
    LLM_MAX_RETRIES,
    LLM_TEMPERATURE,
    LLM_TIMEOUT_SECONDS,
)
from llm.client_base import LLMClient, LLMError
from llm.llm_result import Completion, Usage

T = TypeVar("T", bound=BaseModel)


class OpenAIClient(LLMClient):
    """Calls the OpenAI API with a JSON schema derived from a Pydantic model."""

    def __init__(self, model: str | None = None) -> None:
        self.model = model or EXTRACTION_MODEL
        self._chat = None  # built on first use
        self._encoding = None

    def _get_chat(self):
        if self._chat is None:
            from langchain_openai import ChatOpenAI

            self._chat = ChatOpenAI(
                model=self.model,
                temperature=LLM_TEMPERATURE,
                max_retries=LLM_MAX_RETRIES,
                timeout=LLM_TIMEOUT_SECONDS,
            )
        return self._chat

    def structured(self, system: str, user: str, schema: type[T]) -> Completion:
        # Called from several threads at once when extraction runs in
        # parallel. The runnable is built per call and holds no state; the
        # ChatOpenAI underneath wraps an httpx client, which is built for
        # concurrent use. Two threads racing to build the first ChatOpenAI
        # both succeed and one instance is discarded.
        #
        # include_raw keeps the AIMessage alongside the parsed model, which is
        # the only place token usage is reported.
        runnable = self._get_chat().with_structured_output(
            schema, method="json_schema", include_raw=True
        )
        started = time.perf_counter()
        try:
            reply = runnable.invoke(
                [("system", system), ("human", user)]
            )
        except Exception as exc:
            raise LLMError(f"{self.model}: {exc}") from exc

        if reply.get("parsing_error"):
            raise LLMError(f"{self.model}: reply did not match {schema.__name__}")
        value = reply.get("parsed")
        if value is None:
            raise LLMError(f"{self.model}: no structured reply")

        usage = getattr(reply.get("raw"), "usage_metadata", None) or {}
        return Completion(
            value=value,
            usage=Usage(
                input_tokens=usage.get("input_tokens", 0),
                output_tokens=usage.get("output_tokens", 0),
                seconds=time.perf_counter() - started,
            ),
        )

    def count_tokens(self, text: str) -> int:
        if self._encoding is None:
            import tiktoken

            self._encoding = tiktoken.encoding_for_model(self.model)
        return len(self._encoding.encode(text))
