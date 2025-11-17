"""
Celery configuration for EXPAT project.
"""
import os
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('expat')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Periodic Tasks
app.conf.beat_schedule = {
    'scan-linkedin-jobs-every-hour': {
        'task': 'apps.social_watcher.tasks.scan_all_recruiter_sources',
        'schedule': crontab(minute=0),  # Every hour
    },
    'match-candidates-to-jobs-daily': {
        'task': 'apps.matching.tasks.run_daily_matching',
        'schedule': crontab(hour=2, minute=0),  # Every day at 2 AM
    },
    'send-job-recommendations-daily': {
        'task': 'apps.matching.tasks.send_job_recommendations',
        'schedule': crontab(hour=9, minute=0),  # Every day at 9 AM
    },
    'cleanup-old-data-weekly': {
        'task': 'apps.core.tasks.cleanup_old_data',
        'schedule': crontab(day_of_week=0, hour=3, minute=0),  # Every Sunday at 3 AM
    },
}

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
