from celery import Celery
from kombu import Queue
from src.config import settings

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL
)

celery_app.conf.task_create_missing_queues = True

celery_app.conf.task_queues = (
    Queue("high", routing_key="high"),
    Queue("medium", routing_key="medium"),
    Queue("low", routing_key="low"),
)

celery_app.conf.update(
    task_default_queue="medium",
    task_default_routing_key="medium",
    task_track_started=True,
    worker_prefetch_multiplier=1,
)

celery_app.autodiscover_tasks(["src.worker"])
