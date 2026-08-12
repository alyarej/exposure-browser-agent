"""LLM factory: Gemma 4 31B served through Amazon Bedrock Mantle's
OpenAI-compatible Chat Completions API.

Bedrock Mantle lets any OpenAI-SDK-shaped client talk to Bedrock-hosted models
by swapping only the base_url and api_key — no AWS SigV4 signing needed.
Docs: https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-mantle.html
"""

from __future__ import annotations

from browser_use import ChatOpenAI

from . import config


def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=config.BEDROCK_MODEL_ID,
        base_url=config.BEDROCK_MANTLE_BASE_URL,
        api_key=config.BEDROCK_MANTLE_API_KEY,
    )
