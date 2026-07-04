# AI App Skeleton

**Production-ready template for AI-powered applications.** ARM64 Docker build → GHCR → Dokploy auto-deploy.

Built following the system design principles from [Ras Mic's Pluto architecture](https://www.youtube.com/watch?v=4jy0T98dYoI) — modular AI layer, async-by-default, pgvector for embeddings, and a single CI/CD pipeline that just works.

## Quick Start

```bash
# 1. Create a new project from this template
gh repo create my-project --template jawg-zz/ai-app-skeleton --clone
cd my-project

# 2. Set up Python environment
uv venv && source .venv/bin/activate && uv pip install -r requirements.lock

# 3. Copy and edit env vars
cp .env.example .env
# Fill in DATABASE_URL, OPENAI_API_KEY, etc.

# 4. Start local dev
docker compose up --build
# → http://localhost:8000/docs

# 5. Push -- triggers ARM64 build → GHCR → Dokploy deploy
git add -A && git commit -m "initial" && git push origin main
```

## Local Development

```bash
# Run services (API + PostgreSQL 17+pgvector + Redis + Celery)
docker compose up --build

# Run tests
uv run pytest

# Run migrations
uv run alembic upgrade head

# Create a migration
uv run alembic revision --autogenerate -m "add users table"
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  FastAPI     │────▶│  Celery      │────▶│  AI Providers │
│  (async)     │     │  (workers)   │     │  (OpenAI/Anthropic/Ollama)
└──────┬───────┘     └──────┬───────┘     └──────────────┘
       │                    │
       ▼                    ▼
┌──────────────┐    ┌──────────────┐
│  PostgreSQL   │    │  Redis       │
│  + pgvector   │    │  (broker)    │
└──────────────┘    └──────────────┘
```

## Key Features

| Feature | Implementation |
|---------|---------------|
| **Async API** | FastAPI + SQLAlchemy async + asyncpg |
| **Vector Search** | PostgreSQL 17 + pgvector extension |
| **AI Providers** | OpenAI, Anthropic, Ollama (hot-swappable) |
| **Agent Framework** | Supervisor, RAG, single-agent patterns |
| **Background Tasks** | Celery with Redis broker |
| **Task Scheduling** | Celery beat with configurable schedules |
| **DB Migrations** | Alembic with auto-generation |
| **Container** | Multi-stage ARM64, non-root user, HEALTHCHECK |
| **CI/CD** | GHCR build + push on push to main |
| **Deploy** | Dokploy via cron-based GHCR watcher |

## Stack Decisions (from the video)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Framework** | FastAPI (async) | Native async, automatic OpenAPI docs, Pydantic integration |
| **Database** | PostgreSQL + pgvector | Single DB for relational + vector search (no extra infra) |
| **AI SDK** | Direct provider SDKs | Lightweight, no framework lock-in, full control over API surface |
| **Task Queue** | Celery | Mature, battle-tested, supports scheduling and retries |
| **Container** | Multi-stage with uv | Minimal runtime image, fast builds, dependency caching |
| **Architecture** | Modular AI layer | Swap providers without touching business logic |
| **Deployment** | Dokploy + GHCR | Self-hosted, ARM64-native, no vendor lock-in |

## CI/CD Pipeline

On every push to `main`:
1. GitHub Actions builds `linux/arm64` Docker image
2. Pushes to `ghcr.io/{owner}/{repo}` with `latest` + `sha-{short}` tags
3. Dokploy cron watcher detects new SHA tag → updates provider → Stop → Start

### Required GitHub Secrets

Set these once per project:
- `DOKPLOY_URL` — Your Dokploy instance URL
- `DOKPLOY_API_KEY` — Dokploy API key
- `DOKPLOY_APPLICATION_ID` — Application ID from Dokploy

## Project Structure

```
api/            # FastAPI application
├── main.py         # App factory, lifespan, middleware
├── routes/         # Versioned API routes
└── middleware/     # Auth, CORS, logging

core/               # Business logic
├── config.py           # pydantic-settings
├── db/                 # Database engine + models
├── ai/
│   ├── providers/      # OpenAI, Anthropic, Ollama
│   ├── agents/         # Agent orchestration
│   └── tools/          # Tool definitions
├── models/             # SQLAlchemy models
├── schemas/            # Pydantic schemas
├── services/           # Business logic
├── events/             # Event bus
└── celery/             # Celery app + tasks

migrations/         # Alembic
tests/              # pytest
docs/               # ADRs and decisions
```

## Notes

- **Single Docker image** — The same build runs API, Celery worker, or Celery beat via Dokploy command override
- **pgvector included** — All PostgreSQL instances support vector columns for embeddings
- **No CI deploy trigger** — CI only builds and pushes. Deployment is handled by the cron-based GHCR watcher (`scripts/deploy-watcher.py`)
