"""Chat model adapter for models on Amazon Bedrock Mantle that only support
the OpenAI **Responses** API (not Chat Completions) — which currently
includes ``google.gemma-4-31b``.

browser-use's built-in ``ChatOpenAI`` always calls
``client.chat.completions.create(...)`` (see
``browser_use/llm/openai/chat.py``). Bedrock Mantle rejects some models on
that route with ``"model ... isn't supported on this route"`` and only
serves them through ``client.responses.create(...)``. This adapter
implements browser-use's ``BaseChatModel`` protocol on top of the Responses
API instead, reusing browser-use's own OpenAI message serializer and JSON
schema optimizer so behavior (including vision / screenshots and structured
`done` output) stays consistent with the rest of the framework.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, TypeVar, overload

from browser_use.llm.base import BaseChatModel
from browser_use.llm.exceptions import ModelOutputTruncatedError, ModelProviderError, ModelRateLimitError
from browser_use.llm.messages import BaseMessage
from browser_use.llm.openai.serializer import OpenAIMessageSerializer
from browser_use.llm.schema import SchemaOptimizer
from browser_use.llm.views import ChatInvokeCompletion, ChatInvokeUsage
from openai import APIConnectionError, APIStatusError, AsyncOpenAI, RateLimitError
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def _to_responses_input(openai_messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Chat Completions content parts use type 'text' / 'image_url' (nested dict);
    the Responses API uses 'input_text' / 'input_image' (flat url string)."""
    converted: list[dict[str, Any]] = []
    for message in openai_messages:
        content = message.get("content")
        if isinstance(content, str) or content is None:
            converted.append({"role": message["role"], "content": content or ""})
            continue

        parts: list[dict[str, Any]] = []
        for part in content:
            if part["type"] == "text":
                parts.append({"type": "input_text", "text": part["text"]})
            elif part["type"] == "image_url":
                image_url = part["image_url"]
                parts.append(
                    {
                        "type": "input_image",
                        "image_url": image_url["url"] if isinstance(image_url, dict) else image_url,
                        "detail": (image_url.get("detail", "auto") if isinstance(image_url, dict) else "auto"),
                    }
                )
            else:
                raise ModelProviderError(message=f"Unsupported content part type for Responses API: {part['type']}")
        converted.append({"role": message["role"], "content": parts})
    return converted


@dataclass
class ChatBedrockMantle(BaseChatModel):
    """A minimal Responses-API chat model for Bedrock Mantle models that
    don't support Chat Completions (e.g. google.gemma-4-31b)."""

    model: str
    api_key: str | None = None
    base_url: str | None = None
    timeout: float | None = 120
    max_retries: int = 2
    temperature: float | None = 0.2
    max_output_tokens: int | None = 4096

    @property
    def provider(self) -> str:
        return "bedrock_mantle"

    @property
    def name(self) -> str:
        return self.model

    def _get_client(self) -> AsyncOpenAI:
        return AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
            max_retries=self.max_retries,
        )

    def _get_usage(self, response: Any) -> ChatInvokeUsage | None:
        usage = getattr(response, "usage", None)
        if usage is None:
            return None
        return ChatInvokeUsage(
            prompt_tokens=usage.input_tokens,
            prompt_cached_tokens=usage.input_tokens_details.cached_tokens if usage.input_tokens_details else None,
            prompt_cache_creation_tokens=None,
            prompt_image_tokens=None,
            completion_tokens=usage.output_tokens,
            total_tokens=usage.total_tokens,
        )

    @overload
    async def ainvoke(
        self, messages: list[BaseMessage], output_format: None = None, **kwargs: Any
    ) -> ChatInvokeCompletion[str]: ...

    @overload
    async def ainvoke(self, messages: list[BaseMessage], output_format: type[T], **kwargs: Any) -> ChatInvokeCompletion[T]: ...

    async def ainvoke(
        self, messages: list[BaseMessage], output_format: type[T] | None = None, **kwargs: Any
    ) -> ChatInvokeCompletion[T] | ChatInvokeCompletion[str]:
        chat_style_messages = OpenAIMessageSerializer.serialize_messages(messages)
        responses_input = _to_responses_input(chat_style_messages)  # type: ignore[arg-type]

        request: dict[str, Any] = {"model": self.model, "input": responses_input}
        if self.temperature is not None:
            request["temperature"] = self.temperature
        if self.max_output_tokens is not None:
            request["max_output_tokens"] = self.max_output_tokens

        if output_format is not None:
            request["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": "agent_output",
                    "schema": SchemaOptimizer.create_optimized_json_schema(output_format),
                    "strict": True,
                }
            }

        try:
            response = await self._get_client().responses.create(**request)

            if response.status == "incomplete":
                reason = response.incomplete_details.reason if response.incomplete_details else "unknown"
                raise ModelOutputTruncatedError(
                    message=f"Response was incomplete (reason={reason}); the output may be truncated.",
                    model=self.name,
                )

            text = response.output_text
            usage = self._get_usage(response)

            if output_format is None:
                return ChatInvokeCompletion(completion=text, usage=usage, stop_reason=response.status)

            parsed = output_format.model_validate_json(text)
            return ChatInvokeCompletion(completion=parsed, usage=usage, stop_reason=response.status)

        except ModelProviderError:
            raise
        except RateLimitError as e:
            raise ModelRateLimitError(message=e.message, model=self.name) from e
        except APIConnectionError as e:
            raise ModelProviderError(message=str(e), model=self.name) from e
        except APIStatusError as e:
            raise ModelProviderError(message=e.message, status_code=e.status_code, model=self.name) from e
        except Exception as e:
            raise ModelProviderError(message=str(e), model=self.name) from e
