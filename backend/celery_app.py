import os
from celery import Celery
from celery.signals import task_prerun, task_postrun, task_failure
from .config import settings

celery = Celery(
    'qualitec',
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=['backend.tasks']
)

# Celery configuration
celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='America/Sao_Paulo',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
    worker_max_tasks_per_child=1000,
    worker_prefetch_multiplier=4,
)


@task_prerun.connect
def task_prerun_handler(task_id, task, args, kwargs, **extra):
    """Update task status to 'started' in database"""
    from .database import get_db_cursor
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                UPDATE celery_tasks
                SET status = 'started', updated_at = NOW()
                WHERE task_id = %s
                """,
                (task_id,)
            )
    except Exception as e:
        print(f"Error updating task prerun: {e}")


@task_postrun.connect
def task_postrun_handler(task_id, task, args, kwargs, retval, **extra):
    """Update task status to 'success' in database"""
    from .database import get_db_cursor
    import json
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                UPDATE celery_tasks
                SET status = 'success', result = %s, updated_at = NOW()
                WHERE task_id = %s
                """,
                (json.dumps(retval) if retval else None, task_id)
            )
    except Exception as e:
        print(f"Error updating task postrun: {e}")


@task_failure.connect
def task_failure_handler(task_id, exception, args, kwargs, traceback, einfo, **extra):
    """Update task status to 'failure' in database"""
    from .database import get_db_cursor
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                UPDATE celery_tasks
                SET status = 'failure', error = %s, updated_at = NOW()
                WHERE task_id = %s
                """,
                (str(exception), task_id)
            )
    except Exception as e:
        print(f"Error updating task failure: {e}")


