# Architecture Decision Record: App Template Design

## Status
Accepted

## Context
We need a consistent starting point for all new AI-powered applications.
The template must follow the system design principles from Ras Mic's video
on building Pluto, and integrate seamlessly with our Dokploy deployment.

## Decision

### 1. Single Docker Image, Multiple Entrypoints
The same Docker image serves API, Celery worker, and Celery beat.
Entrypoint is selected via Dokploy's CMD/args override. This reduces
build time and ensures all environments run identical code.

### 2. PostgreSQL + pgvector as Universal Datastore
Use PostgreSQL with pgvector extension for both relational data and
vector embeddings. No separate vector database -- reduces operational
complexity while maintaining query performance.

### 3. Modular AI Provider Layer
Abstract AI providers behind a common interface. Apps never call
OpenAI/Anthropic directly -- they go through core/ai/providers/.
This lets us swap or add providers without touching business logic.

### 4. Celery for Background Work
Heavy AI inference, batch embedding generation, and scheduled tasks
run via Celery workers. The FastAPI layer stays responsive.
Beat scheduler handles recurring tasks (cleanup, periodic AI jobs).

### 5. ARM64 Native Builds
All CI builds target linux/arm64 to match the Dokploy server architecture.
Cross-arch builds use docker/setup-qemu-action for GitHub Actions runners.

### 6. CI Builds Only, Cron Deploys
CI pipeline builds and pushes images only. Deployment is handled by
a cron-based GHCR tag watcher. No Dokploy webhook triggers from CI
(historically unreliable for this setup).

## Consequences
- Positive: Fast, reproducible builds; flexible AI provider support
- Positive: Single code path for API and background workers
- Positive: No vendor lock-in for AI or deployment
- Trade-off: Celery adds operational overhead vs simple queue
- Trade-off: pgvector has lower recall than dedicated vector DBs at scale
