"""
Async SQLAlchemy engine and session management.
"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from core.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    **settings.db_pool_kwargs,
    echo=settings.APP_DEBUG,
)

SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db():
    """Initialize database engine (verify connectivity on startup)."""
    async with engine.begin() as conn:
        await conn.execute("SELECT 1")


async def close_db():
    """Dispose of the database engine on shutdown."""
    await engine.dispose()


async def get_session() -> AsyncSession:  # type: ignore[misc]
    """Dependency injector -- yields an async session."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
