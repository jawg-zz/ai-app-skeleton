"""
Example API route -- demonstrates the pattern for all routes.
"""
from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["example"])


@router.get("/ping")
async def ping():
    return {"pong": True}
