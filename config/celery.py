import os
from celery import Celery


# Set the default django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')


# The configuration object to child process
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load tasks module from all registered django apps
app.autodiscover_tasks()