"""
Configuración de la base de datos y sesión
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# Base para todos los modelos
Base = declarative_base()

# Engine de SQLAlchemy
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 10}
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db_session():
    """Dependency para obtener sesión de BD en endpoints"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@event.listens_for(engine, "connect")
def set_search_path(dbapi_conn, connection_record):
    """Configura el search_path para usar esquema 'tenant'"""
    cursor = dbapi_conn.cursor()
    cursor.execute("SET search_path TO tenant, public")
    cursor.close()
