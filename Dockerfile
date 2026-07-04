# =============================================================================
# Multi-stage ARM64 Dockerfile — AI App Skeleton
# =============================================================================
# Designed for Dokploy GHCR deployment. Targets linux/arm64 (Oracle ARM).
# Builder stage
FROM python:3.13-slim-bookworm AS builder

WORKDIR /build

# Install build deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Fast package management with uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Install dependencies (lock file ensures reproducible builds)
COPY pyproject.toml requirements.lock ./
RUN uv venv /venv && \
    . /venv/bin/activate && \
    uv pip install --no-cache-dir -r requirements.lock

# ---------------------------------------------------------------------------
# Runtime stage
FROM python:3.13-slim-bookworm AS runtime

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 curl \
    && rm -rf /var/lib/apt/lists/*

# Copy venv — no build tools in runtime
COPY --from=builder /venv /venv
ENV PATH="/venv/bin:$PATH" PYTHONUNBUFFERED=1

COPY . .

# Non-root user
RUN addgroup --system --gid 1001 appuser && \
    adduser --system --uid 1001 --gid 1001 appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default: FastAPI with uvicorn. Override via Dokploy command/args for Celery workers.
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
