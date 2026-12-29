"""
SENTINEL — Celery Application Configuration
Background task processing for compute-intensive operations.
"""

from celery import Celery
from config import settings

celery_app = Celery(
    "sentinel",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    # Serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",

    # Timezone
    timezone="UTC",
    enable_utc=True,

    # Task routing
    task_routes={
        "tasks.fusion_tasks.*": {"queue": "fusion"},
        "tasks.detection_tasks.*": {"queue": "detection"},
        "tasks.analysis_tasks.*": {"queue": "analysis"},
        "tasks.training_tasks.*": {"queue": "default"},
    },

    # Task behavior
    task_track_started=True,
    task_time_limit=3600,  # 1 hour hard limit
    task_soft_time_limit=3000,  # 50 minute soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,

    # Result expiry
    result_expires=86400,  # 24 hours

    # Beat schedule for periodic tasks
    beat_schedule={
        "nightly-model-retrain": {
            "task": "tasks.training_tasks.retrain_detection_model",
            "schedule": 86400.0,  # Daily
        },
        "quality-monitoring": {
            "task": "tasks.analysis_tasks.compute_quality_report",
            "schedule": 3600.0,  # Hourly
        },
    },
)

celery_app.autodiscover_tasks(["tasks"])
