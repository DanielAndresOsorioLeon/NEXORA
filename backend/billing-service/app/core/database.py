"""
Configuración de base de datos - Billing Service
FASE 5 - Backend Python/FastAPI
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool
import logging

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# Engine de SQLAlchemy
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    poolclass=NullPool,  # Sin pooling para evitar problemas en desarrollo
    connect_args={"connect_timeout": 10}
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base para modelos
Base = declarative_base()

def get_db():
    """Dependencia para obtener sesión de BD en rutas"""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database error: {e}")
        db.rollback()
        raise
    finally:
        db.close()

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Configuraciones adicionales para la conexión"""
    pass  # PostgreSQL no necesita PRAGMA como SQLite

async def lifespan_database():
    """Gestión del ciclo de vida de la BD"""
    logger.info("Connecting to database...")
    # Crear tablas si no existen
    Base.metadata.create_all(bind=engine)
    logger.info("Database connected")
    yield
    logger.info("Closing database connection...")
    engine.dispose()
    logger.info("Database disconnected")
