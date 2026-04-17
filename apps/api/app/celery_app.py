from celery import Celery

from app.config import settings

celery_app = Celery(
    "datafuse",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    broker_connection_retry_on_startup=True,
)

# Ensure task modules are imported so Celery registers them.
import app.tasks.aggregate  # noqa: E402, F401
import app.tasks.compute  # noqa: E402, F401
import app.tasks.dispatch  # noqa: E402, F401
