"""
Configuración para tests
"""
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Usar BD SQLite en memoria para tests
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def db():
    """Fixture para crear BD de prueba"""
    from app.db.database import Base
    
    Base.metadata.create_all(bind=engine)
    yield TestingSessionLocal
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(db):
    """Fixture para sesión de BD por test"""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client():
    """Fixture para cliente HTTP de prueba"""
    from fastapi.testclient import TestClient
    from app.main import app
    from app.db.database import get_db_session
    
    def override_get_db():
        try:
            yield TestingSessionLocal()
        finally:
            pass
    
    app.dependency_overrides[get_db_session] = override_get_db
    
    yield TestClient(app)
    
    app.dependency_overrides.clear()


@pytest.fixture
def mock_redis():
    """Fixture para mock de Redis"""
    from unittest.mock import MagicMock
    return MagicMock()


# Configuración de pytest
def pytest_configure(config):
    """Configuración inicial de pytest"""
    config.addinivalue_line(
        "markers", "integration: marcar como test de integración"
    )
    config.addinivalue_line(
        "markers", "unit: marcar como test unitario"
    )
    config.addinivalue_line(
        "markers", "slow: marcar como test lento"
    )


# Opciones por defecto para pytest
pytest_plugins = []

# Configurar logging para tests
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
