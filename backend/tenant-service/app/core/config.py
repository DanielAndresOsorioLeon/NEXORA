"""
Configuración de la aplicación Tenant Service
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuración principal del Tenant Service"""
    
    APP_NAME: str = "NEXORA Tenant Service"
    APP_ENV: str = "development"
    DEBUG: bool = True
    
    # Base de datos
    DATABASE_URL: str = "postgresql://nexora:nexora_pass@localhost:5432/nexora_tenant"
    
    # JWT
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    JWT_ISSUER: str = "nexora-identity"
    
    # Admin
    PLATFORM_ADMIN_EMAILS: str = "admin@nexora.local"
    
    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:8000",
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
