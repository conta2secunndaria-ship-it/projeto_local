"""
Database utilities and connection management
"""
import mysql.connector
from mysql.connector import errorcode
from contextlib import contextmanager
from typing import Generator
from .config import settings


def get_db_config(db_required: bool = True) -> dict:
    """Get database configuration"""
    config = {
        'host': settings.DB_HOST,
        'user': settings.DB_USER,
        'password': settings.DB_PASSWORD,
        'port': settings.DB_PORT,
    }
    if db_required:
        config['database'] = settings.DB_NAME
    return config


def get_connection(db_required: bool = True):
    """Get database connection"""
    return mysql.connector.connect(**get_db_config(db_required))


@contextmanager
def get_db_cursor(dictionary: bool = True, db_required: bool = True) -> Generator:
    """
    Context manager for database cursor
    
    Usage:
        with get_db_cursor() as (conn, cur):
            cur.execute("SELECT * FROM users")
            rows = cur.fetchall()
    """
    conn = None
    cur = None
    try:
        conn = get_connection(db_required)
        cur = conn.cursor(dictionary=dictionary) if dictionary else conn.cursor()
        yield conn, cur
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def init_database():
    """Initialize database and create schema if not exists"""
    try:
        conn = get_connection(db_required=True)
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            # Create database if it doesn't exist
            server_conn = get_connection(db_required=False)
            server_cur = server_conn.cursor()
            server_cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{settings.DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
            server_conn.commit()
            server_cur.close()
            server_conn.close()
            conn = get_connection(db_required=True)
        else:
            raise

    cur = conn.cursor()
    
    # Users table with password and role
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cnpj CHAR(14) NOT NULL,
            nome VARCHAR(255) NOT NULL,
            password_hash VARCHAR(255) NULL,
            role ENUM('admin','sales','viewer') DEFAULT 'sales',
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_cnpj (cnpj),
            INDEX idx_created_at (created_at),
            INDEX idx_cnpj (cnpj),
            INDEX idx_role (role)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    # History table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            cnpj CHAR(14) NOT NULL,
            pessoa VARCHAR(255) NOT NULL,
            nome VARCHAR(255) NOT NULL,
            acao ENUM('download','email') NOT NULL,
            produtos JSON NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_hist_cnpj (cnpj),
            INDEX idx_hist_created_at (created_at),
            INDEX idx_hist_acao (acao)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    # Product images table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS product_images (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            filename VARCHAR(255) NOT NULL,
            url VARCHAR(1024) NOT NULL,
            mime VARCHAR(100) NOT NULL,
            size_bytes INT NOT NULL,
            width INT NULL,
            height INT NULL,
            sha256 CHAR(64) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_filename (filename),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    # Email queue table for retry mechanism
    cur.execute("""
        CREATE TABLE IF NOT EXISTS email_queue (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            to_email VARCHAR(255) NOT NULL,
            subject VARCHAR(500) NOT NULL,
            body TEXT NOT NULL,
            attachment_path VARCHAR(1024) NULL,
            cnpj CHAR(14) NULL,
            status ENUM('pending','sent','failed','retry') DEFAULT 'pending',
            attempts INT DEFAULT 0,
            max_attempts INT DEFAULT 3,
            last_error TEXT NULL,
            scheduled_at TIMESTAMP NULL,
            sent_at TIMESTAMP NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_status (status),
            INDEX idx_scheduled_at (scheduled_at),
            INDEX idx_cnpj (cnpj)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    # Celery task tracking
    cur.execute("""
        CREATE TABLE IF NOT EXISTS celery_tasks (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            task_id VARCHAR(255) NOT NULL UNIQUE,
            task_name VARCHAR(255) NOT NULL,
            status ENUM('pending','started','success','failure','retry') DEFAULT 'pending',
            result JSON NULL,
            error TEXT NULL,
            user_id INT NULL,
            cnpj CHAR(14) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_task_id (task_id),
            INDEX idx_status (status),
            INDEX idx_cnpj (cnpj),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    # Audit log for security
    cur.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NULL,
            cnpj CHAR(14) NULL,
            action VARCHAR(100) NOT NULL,
            resource_type VARCHAR(100) NULL,
            resource_id VARCHAR(255) NULL,
            ip_address VARCHAR(45) NULL,
            user_agent TEXT NULL,
            details JSON NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_user_id (user_id),
            INDEX idx_cnpj (cnpj),
            INDEX idx_action (action),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    conn.commit()
    cur.close()
    conn.close()
    
    print("✅ Database initialized successfully")

