"""
Celery application configuration.
"""
from __future__ import annotations

from celery import Celery

from core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "app",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "core.celery.tasks.ai_tasks",
        "core.celery.tasks.data_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,  # 10 min max per task
    task_soft_time_limit=300,  # 5 min soft limit
    worker_max_tasks_per_child=200,
    beat_schedule={
        # Example: run every 5 minutes
        # "cleanup-expired-sessions": {
        #     "task": "core.celery.tasks.data_tasks.cleanup_expired_sessions",
        #     "schedule": 300.0,
        # },
    },
)
