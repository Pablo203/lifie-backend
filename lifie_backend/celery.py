from os import environ
from celery import Celery
from django.conf import settings
import logging

logger = logging.getLogger('lifie_backend')

environ.setdefault('DJANGO_SETTINGS_MODULE', 'lifie_backend.settings')

app = Celery('lifie_backend')
app.config_from_object(settings, namespace='CELERY')
app.autodiscover_tasks()
