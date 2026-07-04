# Architecture Overview

## Component Diagram

```mermaid
graph TB
    subgraph "Frontend"
        SPA[React SPA]
    end
    subgraph "API Layer"
        API[FastAPI]
        MW[Middleware: Auth/CORS]
    end
    subgraph "Background"
        CW[Celery Workers]
        CB[Celery Beat]
    end
    subgraph "Data"
        PG[(PostgreSQL<br/>+ pgvector)]
        RD[(Redis)]
    end
    subgraph "AI Layer"
        OP[OpenAI Provider]
        AN[Anthropic Provider]
        OL[Ollama Provider]
    end
    SPA --> API
    API --> MW
    API --> PG
    API --> RD
    API --> CW
    CW --> AI
    CW --> PG
    CB --> CW
    subgraph AI[AI Providers]
        OP
        AN
        OL
    end
```

## Data Flow

1. User request → FastAPI route (async)
2. Route calls service layer (core/services/)
3. Service may:
   - Query PostgreSQL via SQLAlchemy async session
   - Enqueue Celery task for heavy processing
   - Call AI provider for inference/embeddings
4. Response returned to user
5. Celery workers process queued tasks asynchronously
