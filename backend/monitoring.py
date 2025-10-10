"""
Monitoring, health checks and metrics
"""
import time
from datetime import datetime
from typing import Dict, Literal
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from flask import Response
import mysql.connector
import redis
from .config import settings


# Prometheus metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

pdf_generation_count = Counter(
    'pdf_generation_total',
    'Total PDFs generated',
    ['status']
)

email_sent_count = Counter(
    'emails_sent_total',
    'Total emails sent',
    ['status']
)

active_users = Gauge(
    'active_users',
    'Number of active users'
)

database_connections = Gauge(
    'database_connections',
    'Current database connections'
)


def check_mysql() -> tuple[bool, str]:
    """Check MySQL connection"""
    try:
        from .database import get_connection
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True, "MySQL OK"
    except Exception as e:
        return False, f"MySQL error: {str(e)}"


def check_redis() -> tuple[bool, str]:
    """Check Redis connection"""
    try:
        r = redis.from_url(settings.REDIS_URL, socket_connect_timeout=5)
        r.ping()
        return True, "Redis OK"
    except Exception as e:
        return False, f"Redis error: {str(e)}"


def check_celery() -> tuple[bool, str]:
    """Check Celery worker"""
    try:
        from .celery_app import celery
        inspector = celery.control.inspect(timeout=3)
        stats = inspector.stats()
        if stats:
            return True, f"Celery OK ({len(stats)} workers)"
        return False, "No Celery workers available"
    except Exception as e:
        return False, f"Celery error: {str(e)}"


def get_health_status() -> Dict:
    """
    Get comprehensive health status
    
    Returns:
        {
            "status": "healthy" | "degraded" | "unhealthy",
            "timestamp": "2024-01-01T00:00:00Z",
            "version": "1.0.0",
            "services": {
                "mysql": {"status": "up", "message": "..."},
                "redis": {"status": "up", "message": "..."},
                "celery": {"status": "up", "message": "..."}
            }
        }
    """
    mysql_ok, mysql_msg = check_mysql()
    redis_ok, redis_msg = check_redis()
    celery_ok, celery_msg = check_celery()
    
    services = {
        "mysql": {
            "status": "up" if mysql_ok else "down",
            "message": mysql_msg
        },
        "redis": {
            "status": "up" if redis_ok else "down",
            "message": redis_msg
        },
        "celery": {
            "status": "up" if celery_ok else "down",
            "message": celery_msg
        }
    }
    
    # Determine overall status
    critical_services = ["mysql"]
    degraded_services = ["redis", "celery"]
    
    if not all(services[s]["status"] == "up" for s in critical_services):
        overall_status = "unhealthy"
    elif not all(services[s]["status"] == "up" for s in degraded_services):
        overall_status = "degraded"
    else:
        overall_status = "healthy"
    
    return {
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "version": "1.0.0",
        "environment": settings.ENV,
        "services": services
    }


def metrics_endpoint() -> Response:
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


class RequestMonitor:
    """Context manager for monitoring requests"""
    
    def __init__(self, method: str, endpoint: str):
        self.method = method
        self.endpoint = endpoint
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        status = 500 if exc_type else 200
        
        request_count.labels(
            method=self.method,
            endpoint=self.endpoint,
            status=status
        ).inc()
        
        request_duration.labels(
            method=self.method,
            endpoint=self.endpoint
        ).observe(duration)
        
        return False  # Don't suppress exceptions

