"""
Centralized configuration management with secure defaults
"""
import os
from datetime import timedelta
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation"""
    
    # Database
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "nova_senha"
    DB_NAME: str = "qualitec"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT
    JWT_SECRET_KEY: str = "CHANGE_THIS_SECRET_KEY_IN_PRODUCTION"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRES: int = 3600  # 1 hour
    JWT_REFRESH_TOKEN_EXPIRES: int = 2592000  # 30 days
    
    # Email Configuration
    # SendGrid
    SENDGRID_API_KEY: str | None = None
    EMAIL_FROM: str = "samuel.tarif@gmail.com"
    EMAIL_TO: str = "vendas2@qualitec.ind.br"
    EMAIL_FROM_NAME: str = "Qualitec"
    
    # SMTP (fallback)
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASS: str | None = None
    SMTP_TLS: bool = True
    
    # MinIO
    MINIO_ROOT_USER: str = "minioadmin"
    MINIO_ROOT_PASSWORD: str = "minioadmin"
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_BUCKET: str = "qualitec"
    
    # Security
    CORS_ORIGINS: str = "http://localhost:8080,http://127.0.0.1:8080,http://localhost:8000,http://127.0.0.1:8000"
    PUBLIC_BASE_URL: str = "http://localhost:5000"
    MAX_IMAGE_BYTES: int = 5 * 1024 * 1024  # 5MB
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_DEFAULT: int = 120
    RATE_LIMIT_WINDOW: int = 60
    
    # Environment
    ENV: str = "development"
    DEBUG: bool = False
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=True,
        extra='ignore'
    )
    
    @property
    def is_production(self) -> bool:
        return self.ENV.lower() == "production"
    
    @property
    def database_url(self) -> str:
        return f"mysql+mysqlconnector://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


# Global settings instance
settings = Settings()

