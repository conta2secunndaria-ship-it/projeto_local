import os
import json
import time
from typing import List, Dict
from .celery_app import celery
from .database import get_db_cursor


def generate_proposal_pdf(cnpj_digits: str, nome: str, pessoa: str, produtos: list) -> bytes:
    """Generate PDF (imported from app when needed to avoid circular import)"""
    from .app import generate_proposal_pdf as _gen_pdf
    return _gen_pdf(cnpj_digits, nome, pessoa, produtos)


def sanitize_filename(name: str) -> str:
    """Sanitize filename (imported from app)"""
    from .app import sanitize_filename as _sanitize
    return _sanitize(name)


@celery.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_pdf_task(self, cnpj_digits: str, nome: str, pessoa: str, produtos: list, user_id: int = None):
    """
    Generate PDF asynchronously with retry logic
    
    Returns:
        dict with 'filename', 'path', 'url'
    """
    try:
        # Register task in database
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                INSERT INTO celery_tasks (task_id, task_name, status, user_id, cnpj)
                VALUES (%s, %s, 'pending', %s, %s)
                ON DUPLICATE KEY UPDATE
                    status = 'pending', updated_at = NOW()
                """,
                (self.request.id, 'generate_pdf_task', user_id, cnpj_digits)
            )
        
        pdf_bytes = generate_proposal_pdf(cnpj_digits, nome, pessoa, produtos)
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_dir = os.path.join(base_dir, 'generated')
        os.makedirs(save_dir, exist_ok=True)
        
        ts = time.strftime('%Y%m%d-%H%M%S')
        filename = f"Proposta-{sanitize_filename(nome)}-{ts}.pdf"
        path = os.path.join(save_dir, filename)
        
        with open(path, 'wb') as f:
            f.write(pdf_bytes)
        
        from .config import settings
        url = f"{settings.PUBLIC_BASE_URL}/media/generated/{filename}"
        
        return {
            'filename': filename,
            'path': path,
            'url': url,
            'size': len(pdf_bytes)
        }
    
    except Exception as exc:
        # Retry on failure
        raise self.retry(exc=exc)


@celery.task(bind=True, max_retries=5, default_retry_delay=120)
def send_email_task(
    self,
    to_email: str,
    subject: str,
    body: str,
    attachment_path: str = None,
    cnpj: str = None,
    user_id: int = None
):
    """
    Send email asynchronously with retry logic
    
    Returns:
        dict with 'success', 'message'
    """
    try:
        # Register task
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                INSERT INTO celery_tasks (task_id, task_name, status, user_id, cnpj)
                VALUES (%s, %s, 'pending', %s, %s)
                ON DUPLICATE KEY UPDATE
                    status = 'pending', updated_at = NOW()
                """,
                (self.request.id, 'send_email_task', user_id, cnpj)
            )
        
        from .email_service import EmailService
        success, error = EmailService.send_email_now(
            to_email=to_email,
            subject=subject,
            body=body,
            attachment_path=attachment_path
        )
        
        if not success:
            raise Exception(f"Email send failed: {error}")
        
        return {
            'success': True,
            'message': f'Email sent to {to_email}'
        }
    
    except Exception as exc:
        raise self.retry(exc=exc)


@celery.task
def process_email_queue_task():
    """Process pending emails in queue"""
    from .email_service import EmailService
    processed = EmailService.process_queue(limit=50)
    return {'processed': processed}


@celery.task
def cleanup_old_files_task(days: int = 30):
    """Clean up old generated PDFs"""
    import os
    from datetime import datetime, timedelta
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    generated_dir = os.path.join(base_dir, 'generated')
    
    if not os.path.exists(generated_dir):
        return {'deleted': 0}
    
    cutoff = datetime.now() - timedelta(days=days)
    deleted = 0
    
    for filename in os.listdir(generated_dir):
        filepath = os.path.join(generated_dir, filename)
        if os.path.isfile(filepath):
            file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
            if file_time < cutoff:
                try:
                    os.remove(filepath)
                    deleted += 1
                except Exception as e:
                    print(f"Error deleting {filepath}: {e}")
    
    return {'deleted': deleted, 'cutoff_days': days}


# Periodic tasks configuration
celery.conf.beat_schedule = {
    'process-email-queue': {
        'task': 'backend.tasks.process_email_queue_task',
        'schedule': 60.0,  # Every minute
    },
    'cleanup-old-files': {
        'task': 'backend.tasks.cleanup_old_files_task',
        'schedule': 86400.0,  # Daily
        'kwargs': {'days': 30}
    },
}


