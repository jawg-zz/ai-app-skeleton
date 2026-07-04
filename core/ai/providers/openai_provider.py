"""
OpenAI provider implementation.
"""
from __future__ import annotations

from typing import AsyncIterator

from openai import AsyncOpenAI

from core.config import get_settings
from core.ai.providers import (
    AIProvider,
    CompletionRequest,
    CompletionResponse,
    Message,
)

settings = get_settings()


class OpenAIProvider(AIProvider):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.default_model = "gpt-4o"

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        resp = await self.client.chat.completions.create(
            model=request.model or self.default_model,
            messages=[{"role": m.role, "content": m.content} for m in request.messages],
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            tools=request.tools,
        )
        choice = resp.choices[0]
        return CompletionResponse(
            content=choice.message.content or "",
            model=resp.model,
            usage={
                "prompt_tokens": resp.usage.prompt_tokens if resp.usage else 0,
                "completion_tokens": resp.usage.completion_tokens if resp.usage else 0,
            },
        )

    async def stream_complete(
        self, request: CompletionRequest
    ) -> AsyncIterator[str]:
        stream = await self.client.chat.completions.create(
            model=request.model or self.default_model,
            messages=[{"role": m.role, "content": m.content} for m in request.messages],
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def embed(self, texts: list[str]) -> list[list[float]]:
        resp = await self.client.embeddings.create(
            model=settings.EMBEDDINGS_MODEL,
            input=texts,
        )
        return [item.embedding for item in resp.data]
