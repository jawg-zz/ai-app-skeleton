"""
AI-related Celery tasks (heavy inference, batch processing).
"""
from __future__ import annotations

from core.celery import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def generate_embeddings(self, text_ids: list[str]) -> dict:
    """Generate embeddings for a batch of text records."""
    from core.ai.providers.openai_provider import OpenAIProvider

    provider = OpenAIProvider()
    # ... implementation
    return {"status": "completed", "count": len(text_ids)}


@celery_app.task(bind=True, max_retries=2, default_retry_delay=60)
def run_llm_inference(self, prompt: str, model: str | None = None) -> str:
    """Run LLM inference asynchronously."""
    from core.ai.providers.openai_provider import OpenAIProvider
    from core.ai.providers import CompletionRequest, Message

    provider = OpenAIProvider()
    request = CompletionRequest(
        messages=[Message(role="user", content=prompt)],
        model=model,
    )
    result = provider.complete(request)
    return result.content
