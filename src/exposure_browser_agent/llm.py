"""LLM factory: Gemma 4 31B served through Amazon Bedrock Mantle's
OpenAI-compatible Responses API.

Bedrock Mantle lets any OpenAI-SDK-shaped client talk to Bedrock-hosted models
by swapping only the base_url and api_key — no AWS SigV4 signing needed.
Docs: https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-mantle.html

google.gemma-4-31b is only served through the Responses API, not Chat
Completions (browser-use's built-in ChatOpenAI uses Chat Completions), so we
use our own thin adapter — see bedrock_mantle_llm.py.
"""

from __future__ import annotations

from . import config
from .bedrock_mantle_llm import ChatBedrockMantle


def get_llm() -> ChatBedrockMantle:
    return ChatBedrockMantle(
        model=config.BEDROCK_MODEL_ID,
        base_url=config.BEDROCK_MANTLE_BASE_URL,
        api_key=config.BEDROCK_MANTLE_API_KEY,
    )
