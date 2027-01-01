"""The boundary between this app and whatever generates text.

    LLMClient          the port: prompt and schema in, an instance out
    Completion, Usage  what a call returns, and what it cost
    OpenAIClient       adapter — provider-enforced structured output
    LocalModelClient   adapter — grammar-constrained structured output
    client_for()       the configured client, or a named one
"""

from llm.client_base import LLMClient, LLMError
from llm.dispatch_to_client import CLIENTS, client_for
from llm.llm_result import Completion, Usage
from llm.local_client import LocalModelClient
from llm.openai_client import OpenAIClient

__all__ = [
    "CLIENTS",
    "Completion",
    "LLMClient",
    "LLMError",
    "LocalModelClient",
    "OpenAIClient",
    "Usage",
    "client_for",
]
