# Plan de Acción - FASE 1 Finalización + FASE 2 Inicio

## 🎯 Objetivo
Finalizar FASE 1 (mejoras de código) e iniciar FASE 2 (Testing Backend)

---

## 📌 FASE 1 - COMPLETACIÓN (1-2 horas)

### Tarea 1.6: Integrar caché Redis en endpoints clave ✅ PENDIENTE

**Endpoints a optimizar con @cached:**
1. `GET /organizations` - Listar organizaciones del usuario
2. `GET /organizations/{id}` - Obtener detalles
3. `GET /condominiums` - Listar conjuntos
4. `GET /condominiums/{id}` - Obtener detalles
5. Membresías: `GET /memberships/organizations/{user_id}`

**Cambios necesarios:**
```python
from app.core.cache import CacheManager, cache_key

# En organizations.py
@router.get("", response_model=list[OrganizationResponse])
def list_organizations(...):
    # Implementar caché con invalidación por patrón
    # Invalidar cuando: se crea/actualiza/elimina org
```

**Invalidación de caché:**
- Al crear organización: `invalidate_organization(org_id)`
- Al actualizar: `invalidate_organization(org_id)`
- Al eliminar: `invalidate_organization(org_id)`

---

### Tarea 1.7: Crear migración Alembic para índices ✅ PENDIENTE

**Archivo:**
`alembic/versions/xxx_add_database_indexes.py`

**Contenido:**
```python
from app.core.database_indexes import get_migration_sql

def upgrade():
    # Crear todos los índices
    op.execute(get_migration_sql())

def downgrade():
    # Eliminar índices (opcionales pero recomendados)
    op.execute("DROP INDEX IF EXISTS idx_organizations_slug;")
    # ... etc
```

**Ejecutar:**
```bash
cd backend/tenant-service
alembic upgrade head
```

---

### Tarea 1.8: Validar que todo compila sin errores ✅ PENDIENTE

```bash
# Verificar imports
python -c "from app.core.security import *; from app.core.permissions import *"

# Verificar que FastAPI inicia sin errores
cd backend/tenant-service
python -m uvicorn app.main:app --reload --port 8001
```

---

## 📊 FASE 2 - TESTING BACKEND (Próximas sesiones)

### Estructura de tests
```
backend/tenant-service/tests/
├── __init__.py
├── conftest.py                    # Fixtures comunes
├── unit/
│   ├── test_security.py          # Tests de JWT, permisos
│   ├── test_permissions.py       # Tests de RBAC
│   ├── test_cache.py             # Tests de Redis
│   └── test_audit.py             # Tests de soft delete
└── integration/
    ├── test_organizations.py     # Tests endpoints orgs
    ├── test_condominiums.py      # Tests endpoints condos
    └── test_memberships.py       # Tests endpoints miembros
```

### Objetivos de testing
1. **Cobertura mínima**: 80% de código
2. **Casos cubiertos**:
   - Tokens inválidos/expirados
   - Usuario sin permisos
   - Aislamiento multi-tenant
   - Soft delete y recuperación
   - Paginación (límites, offset)
   - Caché (hit/miss/invalidación)

### Ejemplo de test
```python
# tests/integration/test_organizations.py
def test_create_organization_requires_platform_admin(client, db):
    """Verificar que solo PLATFORM_ADMIN puede crear orgs"""
    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Mi Org",
            "organization_type": "COMPANY"
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    
    # Usuario normal debe obtener 403
    assert response.status_code == 403
    assert "permiso" in response.json()["detail"].lower()

def test_organization_isolation_multi_tenant(client, db):
    """Verificar que org1 no pueda ver datos de org2"""
    # Crear 2 orgs
    # Usuario en org1 intenta ver org2
    # Debe obtener 403
```

---

## 🔄 Dependencias entre fases

```
FASE 1 ✅ COMPLETADA
│
├─→ FASE 1 Extra (Integración)
│   ├─ Aplicar caché
│   ├─ Crear índices
│   └─ Validar compilación
│
└─→ FASE 2 (Testing) ⏭️ SIGUIENTE
    ├─ Tests unitarios (security, permissions)
    ├─ Tests integración (endpoints)
    ├─ Validar aislamiento multi-tenant
    └─ Cobertura 80%
        │
        └─→ FASE 3 (Docker) 🔜
            └─→ FASE 4 (Frontend) 🔜
```

---

## 📋 Checklist de Finalización

### ✅ FASE 1 Completada
- [x] 1.1 Seguridad JWT + RBAC
- [x] 1.2 Redis Caching
- [x] 1.3 Paginación
- [x] 1.4 Índices de BD
- [x] 1.5 Soft Delete + Audit

### ⏳ FASE 1 Extra (Próximo)
- [ ] 1.6 Integrar caché en endpoints
- [ ] 1.7 Crear migraciones de índices
- [ ] 1.8 Validar compilación sin errores
- [ ] 1.9 Hacer commit final

### ⏭️ FASE 2 (Después de FASE 1 Extra)
- [ ] 2.1 Configurar pytest y fixtures
- [ ] 2.2 Tests unitarios (security, permissions)
- [ ] 2.3 Tests de integración (endpoints)
- [ ] 2.4 Tests de aislamiento multi-tenant
- [ ] 2.5 Validar cobertura >= 80%
- [ ] 2.6 CI/CD con pytest automático

---

## ⚡ Estimaciones de Tiempo

| Fase | Tarea | Tiempo |
|------|-------|--------|
| 1 Extra | Integrar caché | 30 min |
| 1 Extra | Migraciones índices | 20 min |
| 1 Extra | Validar compilación | 10 min |
| **Subtotal FASE 1 Extra** | | **~1 hora** |
| 2.1 | Setup pytest | 20 min |
| 2.2 | Tests unitarios | 1.5 horas |
| 2.3 | Tests integración | 2 horas |
| 2.4 | Tests multi-tenant | 1 hora |
| 2.5 | Cobertura + fixes | 1 hora |
| **Total FASE 2** | | **~5.5 horas** |

---

## 🚀 Siguiente Sesión

### Recomendación:
1. ✅ Completar FASE 1 Extra (1 hora)
2. ✅ Iniciar FASE 2 (testing setup y primeros tests)
3. ✅ Iterar hasta 80% de cobertura

**Resultado esperado:**
- Backend 100% seguro (JWT + RBAC)
- Backend 80% testeado
- Listos para Docker + Frontend

---

## 📝 Notas de Desarrollo

### Variables de entorno necesarias
```env
# JWT
JWT_ALGORITHM=HS256
JWT_ISSUER=nexora-identity
JWT_SECRET_KEY=dev-secret-key-change-in-prod

# Redis
REDIS_URL=redis://localhost:6379

# Admin
PLATFORM_ADMIN_EMAILS=admin@example.com
```

### Docker para desarrollo local
```bash
# Iniciar Redis (necesario para caché)
docker run -d -p 6379:6379 redis:7

# Iniciar PostgreSQL (si no está en Docker Compose)
docker run -d -p 5432:5432 \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=nexora \
  postgres:16
```

### Comandos útiles
```bash
# Instalar dependencias
pip install -r requirements.txt

# Tests unitarios
pytest tests/unit -v --cov=app

# Tests integración
pytest tests/integration -v

# Todos los tests
pytest --cov=app --cov-report=html

# Iniciar servidor de desarrollo
uvicorn app.main:app --reload --port 8001
```

---

**Preparado por**: Copilot  
**Fecha**: Hoy  
**Estado**: LISTO PARA IMPLEMENTAR
