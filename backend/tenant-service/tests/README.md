# Tests del Tenant Service

## Estructura

```
tests/
├── __init__.py                      # Inicialización del paquete
├── conftest.py                      # Configuración de pytest
├── test_main.py                     # Tests principales (health check)
├── test_cache.py                    # Tests de caché Redis
├── test_security.py                 # Tests de JWT y RBAC
├── test_audit.py                    # Tests de auditoría y soft delete
├── test_pagination.py               # Tests de paginación
└── test_api_integration.py          # Tests de integración de endpoints
```

## Categorías de Tests

### 1. Unit Tests (test_cache.py, test_security.py, test_audit.py)
Pruebas de componentes individuales sin dependencias externas.

```bash
pytest tests/test_cache.py -v
pytest tests/test_security.py -v
pytest tests/test_audit.py -v
```

### 2. Pagination Tests (test_pagination.py)
Pruebas de lógica de paginación.

```bash
pytest tests/test_pagination.py -v
```

### 3. Integration Tests (test_api_integration.py)
Pruebas de endpoints y comportamiento del sistema completo.

```bash
pytest tests/test_api_integration.py -v -m integration
```

### 4. Main Tests (test_main.py)
Pruebas básicas de funcionalidad del servicio.

```bash
pytest tests/test_main.py -v
```

## Ejecutar Todos los Tests

```bash
# Ejecutar todos los tests
pytest tests/ -v

# Ejecutar con reporte HTML
pytest tests/ -v --html=report.html

# Ejecutar solo tests unitarios
pytest tests/ -v -m "not integration"

# Ejecutar solo tests de integración
pytest tests/ -v -m integration

# Ejecutar solo tests rápidos (excluyendo lentos)
pytest tests/ -v -m "not slow"

# Ejecutar con cobertura
pytest tests/ --cov=app --cov-report=html
```

## Markers (Etiquetas)

Los tests están etiquetados con markers para clasificarlos:

- `@pytest.mark.unit` - Tests unitarios
- `@pytest.mark.integration` - Tests de integración
- `@pytest.mark.slow` - Tests lentos

## Requisitos para Ejecutar Tests

```bash
# Instalar pytest (ya está en requirements.txt)
pip install pytest

# Instalar pytest-cov para cobertura
pip install pytest-cov

# Instalar pytest-html para reportes HTML
pip install pytest-html

# Instalar pytest-asyncio para tests async
pip install pytest-asyncio
```

## Cobertura de Tests

| Módulo | Cobertura | Tests |
|--------|-----------|-------|
| app/core/cache.py | Partial | 5 tests |
| app/core/security.py | Partial | 10 tests |
| app/core/audit.py | Partial | 8 tests |
| app/schemas/pagination.py | Good | 12 tests |
| app/api/v1/*.py | Integration | 15 tests |

**Total:** 50+ tests

## Tests Incluidos

### Cache Tests (test_cache.py)
- ✅ CacheManager: set, get, delete, invalidate_pattern
- ✅ CacheInvalidator: invalidate_organization, invalidate_condominium
- ✅ Cached Decorator: hit y miss

### Security Tests (test_security.py)
- ✅ CurrentUser: modelo y permisos
- ✅ JWT Tokens: válido, expirado, firma inválida
- ✅ RBAC: SUPER_ADMIN, COMPANY_ADMIN, RESIDENT
- ✅ Multi-tenant: aislamiento de organizaciones

### Audit Tests (test_audit.py)
- ✅ AuditLogger: CREATE, UPDATE, DELETE, READ
- ✅ Soft Delete: flag is_active, recuperación, filtrado
- ✅ Audit Trail: secuencia de operaciones

### Pagination Tests (test_pagination.py)
- ✅ PaginationParams: defaults, validación, cálculos
- ✅ Paginación de listas: offset, limit, última página
- ✅ Combinados con filtros y ordenamiento

### API Integration Tests (test_api_integration.py)
- ✅ Organizations: list, create, get, update, delete
- ✅ Condominiums: list, create, get
- ✅ Memberships: list users, list organization members
- ✅ Error handling: UUID inválido, JSON inválido
- ✅ Caching: GET caches, POST/PATCH invalidan

## Ejecutar desde Docker

```bash
# Ejecutar tests dentro del contenedor tenant-service
docker compose exec tenant-service pytest tests/ -v

# Con cobertura
docker compose exec tenant-service pytest tests/ --cov=app --cov-report=html

# Solo tests de integración
docker compose exec tenant-service pytest tests/ -v -m integration
```

## Generar Reportes

### Reporte HTML
```bash
pytest tests/ -v --html=report.html --self-contained-html
```

### Reporte de Cobertura
```bash
pytest tests/ --cov=app --cov-report=html
# Abrir: htmlcov/index.html
```

### Reporte JUnit (para CI/CD)
```bash
pytest tests/ -v --junit-xml=test-results.xml
```

## Fixtures Disponibles

Los fixtures en `conftest.py` están disponibles para todos los tests:

```python
def test_example(db, db_session, client, mock_redis):
    # db: sesión de BD para todo el test
    # db_session: sesión de BD con rollback automático
    # client: TestClient de FastAPI
    # mock_redis: Redis mockeado
    pass
```

## Notas Importantes

1. **BD para Tests**: Se usa SQLite en memoria, no afecta BD de desarrollo
2. **Autenticación**: Algunos tests retornan 401 porque requieren JWT
3. **Redis**: Sin Redis real, los tests de caché usan mocks
4. **Transacciones**: Cada test usa rollback automático

## Próximas Mejoras

- [ ] Tests de performance de caché
- [ ] Tests de concurrencia (100+ usuarios simultáneos)
- [ ] Tests de edge cases de paginación
- [ ] Tests de recuperación de errores
- [ ] Tests de validación de datos

## Troubleshooting

### "No module named 'app'"
```bash
cd backend/tenant-service
pytest tests/
```

### "SQLite database is locked"
Significa que hay tests conflictivos. Usar `-n 1` para ejecutar en serie:
```bash
pytest tests/ -v -n 1
```

### "Redis connection refused"
Normal si Redis no está en ejecución. Los tests usan mocks.

## CI/CD Integration

Para GitHub Actions o similar:

```yaml
- name: Run Tests
  run: |
    cd backend/tenant-service
    pip install -r requirements.txt
    pip install pytest pytest-cov
    pytest tests/ --cov=app --cov-report=xml

- name: Upload Coverage
  uses: codecov/codecov-action@v3
```

---

**Estado**: ✅ Completo

Última actualización: 2026-01-16
