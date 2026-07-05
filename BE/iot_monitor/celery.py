import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'iot_monitor.settings')

app = Celery('iot_monitor')

# Đọc config từ Django settings, namespace CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')

# Tự discover tasks trong tất cả INSTALLED_APPS
app.autodiscover_tasks()
