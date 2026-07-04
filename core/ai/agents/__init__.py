"""
Agent orchestration patterns adapted from Ras Mic's Pluto system design:
- Single agent (simple tool-use)
- Supervisor agent (routing)
- RAG Agent (retrieval-augmented generation)
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class AgentContext:
    """Shared context passed through agent execution."""
    user_id: str | None = None
    session_id: str | None = None
    metadata: dict = field(default_factory=dict)


class BaseAgent(ABC):
    """Base agent with common lifecycle."""

    def __init__(self, context: AgentContext | None = None):
        self.context = context or AgentContext()

    @abstractmethod
    async def run(self, input_text: str) -> str:
        ...


class SupervisorAgent(BaseAgent):
    """
    Routes requests to specialized sub-agents.
    Key design decision (from video): keep routing logic thin --
    the supervisor should classify, not reason deeply.
    """

    def __init__(self, agents: dict[str, BaseAgent], **kwargs):
        super().__init__(**kwargs)
        self.agents = agents

    async def run(self, input_text: str) -> str:
        # Classify intent, route to sub-agent
        intent = await self._classify(input_text)
        agent = self.agents.get(intent)
        if agent:
            return await agent.run(input_text)
        return await self._fallback(input_text)

    async def _classify(self, text: str) -> str:
        """Thin classification -- use fast/cheap model."""
        return "general"

    async def _fallback(self, text: str) -> str:
        return "I could not route this request to a specialized agent."
