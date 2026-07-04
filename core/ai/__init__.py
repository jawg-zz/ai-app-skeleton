"""
AI integration layer -- providers, agents, and tools.
"""
from core.ai.providers.openai_provider import OpenAIProvider


def get_provider(name: str = "openai"):
    """Provider factory -- returns the configured AI provider."""
    providers = {
        "openai": OpenAIProvider,
    }
    cls = providers.get(name)
    if not cls:
        raise ValueError(f"Unknown provider: {name}")
    return cls()
