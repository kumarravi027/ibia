import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ibia_v1.settings')  # Replace 'proj' with your project name

app = Celery('ibia_v1')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
