# Import celery app khi Django khởi động để @shared_task hoạt động
from .celery import app as celery_app  # noqa: F401

__all__ = ('celery_app',)
