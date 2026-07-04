"""
AI Provider abstractions -- single interface for OpenAI, Anthropic, Ollama.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator


@dataclass
class Message:
    role: str  # "user" | "assistant" | "system"
    content: str


@dataclass
class CompletionRequest:
    messages: list[Message]
    model: str | None = None
    temperature: float = 0.7
    max_tokens: int = 4096
    stream: bool = False
    tools: list[dict] | None = None


@dataclass
class CompletionResponse:
    content: str
    model: str
    usage: dict = field(default_factory=dict)


class AIProvider(ABC):
    """Abstract base for all AI providers."""

    @abstractmethod
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        ...

    @abstractmethod
    async def stream_complete(
        self, request: CompletionRequest
    ) -> AsyncIterator[str]:
        ...

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        ...
