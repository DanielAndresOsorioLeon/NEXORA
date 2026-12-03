"""
Configuración del Billing Service
FASE 5 - Backend Python/FastAPI
"""

import os
from functools import lru_cache
from typing import Optional

class Settings:
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "NEXORA Billing Service"
    PROJECT_VERSION: str = "1.0.0"
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://admin:admin123@postgres:5432/nexora_billing"
    )
    DB_ECHO: bool = os.getenv("DB_ECHO", "False").lower() == "true"
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/1")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    BACKEND_CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:4200",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:4200",
    ]
    
    # Microservices
    TENANT_SERVICE_URL: str = os.getenv(
        "TENANT_SERVICE_URL",
        "http://tenant-service:8080"
    )
    IDENTITY_SERVICE_URL: str = os.getenv(
        "IDENTITY_SERVICE_URL",
        "http://identity-service:8000"
    )
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Email (opcional - para Phase 2)
    SMTP_HOST: Optional[str] = os.getenv("SMTP_HOST")
    SMTP_PORT: Optional[int] = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    EMAILS_FROM: Optional[str] = os.getenv("EMAILS_FROM", "noreply@nexora.com")
    
    # Feature Flags
    ENABLE_PDF_GENERATION: bool = True
    ENABLE_EMAIL_NOTIFICATIONS: bool = False  # Habilitar en Phase 2
    ENABLE_BATCH_OPERATIONS: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()
