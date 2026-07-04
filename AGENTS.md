# =============================================================================
# AGENTS.md — AI coding agent instructions for this project
# =============================================================================
# This file teaches AI coding agents (OpenCode, Claude Code, Cursor) how to
# work within this project's architecture. Keep it up to date.

## Project Overview

AI-optimized FastAPI application with PostgreSQL (pgvector), Celery, and
multi-provider AI support. Deployed via Dokploy + GHCR. Targets linux/arm64.

## Architecture Principles

1. **Modular AI layer** — All AI provider calls go through `core/ai/providers/`.
   Never call OpenAI/Anthropic directly from routes or services.
2. **Async everywhere** — Routes, DB sessions, and AI calls use async/await.
   Celery for blocking operations (heavy inference, batch embeddings).
3. **Single Docker image** — The same image runs API server, Celery worker,
   or Celery beat (selected via CMD/command override in Dokploy).
4. **pgvector built in** — All PG instances support vector embeddings for RAG.
   Use `Vector` type from `sqlalchemy.sql.sqltypes` for embedding columns.
5. **Pydantic for validation** — Request/response schemas in `core/schemas/`.
   Config in `core/config.py` via pydantic-settings.

## Project Structure

```
api/main.py          # FastAPI app, lifespan, routes
core/config.py       # pydantic-settings (single source of truth)
core/db/             # SQLAlchemy async engine + Base + mixins
core/ai/providers/   # AI provider adapters (OpenAI, Anthropic, Ollama)
core/ai/agents/      # Agent orchestration patterns
core/models/         # SQLAlchemy models
core/schemas/        # Pydantic schemas
core/services/       # Business logic
core/celery/         # Celery app + tasks + beat schedule
migrations/          # Alembic migrations
tests/               # pytest + pytest-asyncio
```

## Patterns to Follow

### Adding a new API route
1. Create route file in `api/routes/` (use APIRouter with prefix)
2. Import and include in `api/main.py`
3. Add Pydantic schemas in `core/schemas/`
4. Add tests in `tests/test_api/`

### Adding a new DB model
1. Define model in `core/models/` (inherit Base + UUIDMixin/TimestampMixin)
2. Import in `core/db/models.py` so Alembic detects it
3. Run `alembic revision --autogenerate -m "description"`
4. Review the migration before applying

### Adding a new AI provider
1. Create file in `core/ai/providers/` implementing `AIProvider` ABC
2. Register in the provider factory
3. Add credentials to `.env.example` and `core/config.py`

### Adding a Celery task
1. Create task function in `core/celery/tasks/` with `@celery_app.task` decorator
2. Add task name to `celery_app.conf.include` in `core/celery/__init__.py`
3. For recurring tasks, add to `beat_schedule` dict

## Deployment

- CI builds ARM64 image → pushes to GHCR → Dokploy auto-deploy (cron watcher)
- Never modify `.github/workflows/docker-publish.yml` without updating the docs
- Health endpoint: `GET /health` returns `{"status":"ok"}`
