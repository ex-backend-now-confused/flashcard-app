"""The boundary between this app and whatever generates text.

    LLMClient          the port: prompt and schema in, an instance out
    Completion, Usage  what a call returns, and what it cost
    OpenAIClient       adapter — provider-enforced structured output
    LocalModelClient   adapter — grammar-constrained structured output
"""

from llm.client_base import LLMClient, LLMError
from llm.llm_result import Completion, Usage
from llm.local_client import LocalModelClient
from llm.openai_client import OpenAIClient

__all__ = [
    "Completion",
    "LLMClient",
    "LLMError",
    "LocalModelClient",
    "OpenAIClient",
    "Usage",
]
