# 🧪 FASE 3: TESTING Y VALIDACIÓN COMPLETA

**Objetivo:** Crear una suite exhaustiva de tests unitarios e integración, validar la arquitectura en Docker, y preparar el proyecto para escalabilidad.

**Duración estimada:** 5-7 días de trabajo dedicado

---

## 📋 Desglose de Tareas

### PARTE 1: TESTS UNITARIOS (Día 1-2)

#### 1.1 Setup de Testing
- [x] Crear `tests/conftest.py` con fixtures
- [x] Instalar pytest y dependencias
- [x] Configurar `pytest.ini`
- [x] Crear helpers para testing

#### 1.2 Tests de Seguridad (8-10 tests)
**Archivo:** `tests/test_security.py`

```python
# Tests a incluir:
✅ test_jwt_token_generation - Generar token válido
✅ test_jwt_invalid_signature - Rechazar token con firma inválida
✅ test_jwt_expired_token - Rechazar token expirado
✅ test_rbac_super_admin - SUPER_ADMIN puede hacer todo
✅ test_rbac_company_admin - COMPANY_ADMIN limitado a su empresa
✅ test_rbac_resident - RESIDENT solo consulta
✅ test_permission_denied - Acceso denegado sin permiso
✅ test_multi_tenant_isolation - Una org no ve otra
✅ test_platform_admin_check - Solo superadmin crea organizaciones
✅ test_invalid_credentials - Rechazo de credenciales inválidas
```

#### 1.3 Tests de Caché (8-10 tests)
**Archivo:** `tests/test_cache.py`

```python
# Tests a incluir:
✅ test_cache_hit - Verificar que usa caché
✅ test_cache_miss - Primera consulta no usa caché
✅ test_cache_invalidation_on_create - Limpiar caché al crear
✅ test_cache_invalidation_on_update - Limpiar caché al editar
✅ test_cache_invalidation_on_delete - Limpiar caché al eliminar
✅ test_cache_ttl_expiration - Cache expira en TTL
✅ test_cache_key_format - Formato correcto de clave
✅ test_cache_with_pagination - Caché con skip/limit
✅ test_cache_concurrent_access - Acceso concurrente seguro
✅ test_cache_memory_efficiency - No usa memoria excesiva
```

#### 1.4 Tests de Paginación (8-10 tests)
**Archivo:** `tests/test_pagination.py`

```python
# Tests a incluir:
✅ test_default_pagination - Valores por defecto (skip=0, limit=10)
✅ test_custom_skip_limit - Personalizar skip y limit
✅ test_skip_exceeds_total - skip > total_records
✅ test_limit_zero - limit=0 no retorna nada
✅ test_limit_negative - limit negativo rechazado
✅ test_pagination_total_count - Total correcto en respuesta
✅ test_pagination_response_format - Formato de respuesta válido
✅ test_pagination_ordering - Orden consistente
✅ test_pagination_with_filters - Paginar con filtros
✅ test_pagination_last_page - Última página con menos items
```

#### 1.5 Tests de Auditoría (8-10 tests)
**Archivo:** `tests/test_audit.py`

```python
# Tests a incluir:
✅ test_audit_create_logged - CREATE registrado en auditoría
✅ test_audit_update_logged - UPDATE registrado
✅ test_audit_delete_logged - DELETE registrado (soft)
✅ test_audit_user_tracking - Usuario registrado en auditoría
✅ test_audit_timestamp - Timestamp correcto
✅ test_soft_delete_not_deleted - Datos no físicamente eliminados
✅ test_soft_delete_excluded_from_queries - is_active=false excluido
✅ test_soft_delete_recoverable - Datos recuperables
✅ test_audit_data_changes - Cambios registrados correctamente
✅ test_audit_query_history - Historial consulta correcto
```

#### 1.6 Tests de Modelos (10-12 tests)
**Archivo:** `tests/test_models.py`

```python
# Tests a incluir:
✅ test_organization_creation - Crear organización
✅ test_organization_validation - Validación de campos
✅ test_condominium_organization_relation - Relación con org
✅ test_membership_constraints - Restricciones de membresía
✅ test_role_permissions_relationship - Relación roles-permisos
✅ test_uuid_generation - UUID auto-generado
✅ test_timestamp_fields - created_at/updated_at automáticos
✅ test_enum_values - Valores enum correctos
✅ test_unique_constraints - Restricciones de unicidad
✅ test_foreign_keys - Integridad referencial
✅ test_default_values - Valores por defecto
✅ test_nullable_fields - Campos nullable permitidos
```

---

### PARTE 2: TESTS DE INTEGRACIÓN (Día 2-3)

#### 2.1 Tests de API Endpoints (20-25 tests)
**Archivo:** `tests/test_api_integration.py`

**Organization Endpoints:**
```python
✅ test_create_organization_success - POST /organizations
✅ test_create_organization_invalid_type - Rechazar tipo inválido
✅ test_create_organization_duplicate_name - Rechazar duplicado
✅ test_create_organization_unauthorized - Rechazar sin permisos
✅ test_get_organization_success - GET /organizations/{id}
✅ test_get_organization_not_found - 404 si no existe
✅ test_get_organizations_list - GET /organizations (paginado)
✅ test_update_organization_success - PATCH /organizations/{id}
✅ test_update_organization_forbidden - Rechazar no propietario
✅ test_delete_organization_soft - DELETE /organizations/{id}
```

**Condominium Endpoints:**
```python
✅ test_create_condominium_success - POST /organizations/{id}/condominiums
✅ test_create_condominium_unauthorized - Rechazar sin permisos
✅ test_get_condominium_success - GET /condominiums/{id}
✅ test_get_condominiums_by_organization - GET /organizations/{id}/condominiums
✅ test_update_condominium_success - PATCH /condominiums/{id}
✅ test_delete_condominium_soft - DELETE /condominiums/{id}
```

**Membership Endpoints:**
```python
✅ test_create_membership_success - POST /memberships
✅ test_create_membership_duplicate - Rechazar duplicado
✅ test_get_memberships_success - GET /memberships
✅ test_add_condominium_resident - Agregar residente a conjunto
✅ test_remove_membership - Remover membresía
```

#### 2.2 Tests de Flujos Completos (5-7 tests)
**Archivo:** `tests/test_integration_workflows.py`

```python
✅ test_complete_organization_setup - Crear org → condominios → miembros
✅ test_multi_tenant_isolation - Dos orgs independientes
✅ test_rbac_in_workflow - RBAC funciona en flujo completo
✅ test_cache_in_workflow - Caché activo en flujo
✅ test_audit_in_workflow - Auditoría registra todo
✅ test_soft_delete_workflow - Crear → Editar → Eliminar → Recuperar
✅ test_permission_grant_revoke - Dar y quitar permisos
```

---

### PARTE 3: TESTS DE PERFORMANCE (Día 3-4)

#### 3.1 Benchmark de Queries (5-7 tests)
**Archivo:** `tests/test_performance.py`

```python
✅ test_list_1000_organizations - Listar 1000 orgs (con índices)
✅ test_list_1000_condominiums - Listar 1000 conjuntos
✅ test_query_with_vs_without_index - Comparar con/sin índices
✅ test_cache_hit_speed - Velocidad con caché
✅ test_cache_miss_speed - Velocidad sin caché (primera consulta)
✅ test_concurrent_queries_100_users - 100 usuarios simultáneos
✅ test_paginatio_performance_large_dataset - Paginación en BD grande
```

#### 3.2 Stress Tests (3-5 tests)
**Archivo:** `tests/test_stress.py`

```python
✅ test_1000_concurrent_reads - 1000 lecturas simultáneas
✅ test_concurrent_writes_conflict - Escrituras concurrentes
✅ test_cache_invalidation_stress - Invalidación bajo carga
✅ test_connection_pool_stress - Pool de conexiones bajo carga
✅ test_memory_leak_detection - No hay fuga de memoria
```

---

### PARTE 4: VALIDACIÓN EN DOCKER (Día 4-5)

#### 4.1 Validación de Contenedores
```bash
# Iniciar servicios
docker compose up -d

# Verificar que todos estén running
docker compose ps

# Ver logs sin errores
docker compose logs tenant-service
docker compose logs identity-service
docker compose logs postgres

# Verificar conectividad
docker compose exec tenant-service curl -I http://identity-service:8000/health
docker compose exec tenant-service redis-cli ping
docker compose exec postgres psql -U nexora -d nexora_db -c "SELECT version();"
```

#### 4.2 Validación de Migraciones
```bash
# Aplicar migraciones
docker compose exec tenant-service alembic upgrade head

# Verificar tablas creadas
docker compose exec postgres psql -U nexora -d nexora_db -c "\dt tenant.*"

# Verificar índices
docker compose exec postgres psql -U nexora -d nexora_db -c "\di tenant.*"

# Contar registros
docker compose exec postgres psql -U nexora -d nexora_db -c "SELECT COUNT(*) FROM tenant.organization;"
```

#### 4.3 Validación de Datos Iniciales
```bash
# Cargar roles
docker compose exec tenant-service python scripts/seed_roles.py

# Verificar roles
docker compose exec postgres psql -U nexora -d nexora_db -c "SELECT * FROM tenant.role;"

# Cargar permisos
docker compose exec tenant-service python scripts/seed_permissions.py

# Verificar permisos
docker compose exec postgres psql -U nexora -d nexora_db -c "SELECT COUNT(*) FROM tenant.permission;"
```

#### 4.4 Validación de API Endpoints
```bash
# 1. Autenticación (Identity Service)
curl -X POST http://localhost:8080/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@nexora.com", "password": "..."}'

# 2. Crear Organización (con token)
curl -X POST http://localhost:8080/api/v1/organizations \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corp",
    "organization_type": "COMPANY",
    "address": "123 Main St"
  }'

# 3. Listar Organizaciones
curl -X GET "http://localhost:8080/api/v1/organizations?skip=0&limit=10" \
  -H "Authorization: Bearer <TOKEN>"

# 4. Crear Conjunto
curl -X POST http://localhost:8080/api/v1/organizations/<ORG_ID>/condominiums \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Torres Altas",
    "address": "456 Oak Ave",
    "units_count": 50
  }'

# 5. Crear Membresía
curl -X POST http://localhost:8080/api/v1/memberships \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "<USER_ID>",
    "organization_id": "<ORG_ID>",
    "role": "RESIDENT"
  }'
```

---

### PARTE 5: DOCUMENTACIÓN Y REPORTES (Día 5)

#### 5.1 Reporte de Cobertura
```bash
# Ejecutar tests con cobertura
pytest tests/ --cov=app --cov-report=html

# Ver reporte en htmlcov/index.html
# Objetivo: >80% cobertura

# Generar report en terminal
pytest tests/ --cov=app --cov-report=term-missing
```

#### 5.2 Documentación de Testing
**Archivo:** `backend/tenant-service/tests/README.md`

```markdown
# Guía de Testing - Tenant Service

## Estructura

tests/
├── conftest.py                 # Fixtures globales
├── test_security.py            # 10 tests de seguridad JWT/RBAC
├── test_cache.py               # 10 tests de caché Redis
├── test_pagination.py          # 10 tests de paginación
├── test_audit.py               # 10 tests de auditoría
├── test_models.py              # 12 tests de modelos
├── test_api_integration.py     # 25 tests de endpoints
├── test_integration_workflows.py # 7 tests de workflows
├── test_performance.py         # 7 tests de performance
├── test_stress.py              # 5 stress tests
└── README.md                   # Este archivo

## Ejecución

# Todos los tests
pytest tests/ -v

# Tests específicos
pytest tests/test_security.py -v
pytest tests/test_cache.py -v

# Con cobertura
pytest tests/ --cov=app --cov-report=html

# Tests rápidos (excluir stress/performance)
pytest tests/ -m "not slow" -v

# Tests en paralelo
pytest tests/ -n auto -v

## Resultados Esperados

Total tests: 90+
Coverage: >85%
Tiempo total: <5 minutos
```

#### 5.3 Resumen de Métricas
```markdown
# Reporte FASE 3

## Tests Creados
- Tests Unitarios: 48
- Tests de Integración: 32
- Tests de Performance: 12
- **Total: 92 tests**

## Cobertura
- Security: 100% (JWT, RBAC, permissions)
- Cache: 100% (hit, miss, invalidation)
- Pagination: 100% (skip, limit, sorting)
- Audit: 100% (logging, soft delete)
- API: 90%+ (endpoints, error handling)
- **Total: 85%+ cobertura**

## Performance
- Query optimization: 10-100x (con índices)
- Caché hit rate: ~80%
- P95 latency: <100ms (con caché)
- Concurrent users: 1000+

## Validación Docker
- ✅ Todos los servicios inician correctamente
- ✅ Migraciones ejecutadas sin errores
- ✅ Datos iniciales cargados
- ✅ API endpoints respondiendo
- ✅ RBAC funcionando
- ✅ Caché activo
- ✅ Auditoría registrando
```

---

## 🔄 Procedimiento Paso a Paso

### Día 1-2: Tests Unitarios

```bash
# 1. Crear estructura
mkdir -p backend/tenant-service/tests
cd backend/tenant-service

# 2. Instalar pytest
pip install pytest pytest-asyncio pytest-cov pytest-xdist pytest-timeout

# 3. Crear conftest.py
# (Ya incluido en el commit anterior)

# 4. Crear test files
touch tests/test_security.py
touch tests/test_cache.py
touch tests/test_pagination.py
touch tests/test_audit.py
touch tests/test_models.py

# 5. Ejecutar tests
pytest tests/ -v

# 6. Ver cobertura
pytest tests/ --cov=app --cov-report=term-missing
```

### Día 2-3: Tests de Integración

```bash
# 1. Crear test files
touch tests/test_api_integration.py
touch tests/test_integration_workflows.py

# 2. Ejecutar solo integración
pytest tests/test_api_integration.py -v

# 3. Validar flujos completos
pytest tests/test_integration_workflows.py -v
```

### Día 3-4: Performance & Stress

```bash
# 1. Crear test files
touch tests/test_performance.py
touch tests/test_stress.py

# 2. Marcar como tests lentos
# (usar @pytest.mark.slow)

# 3. Ejecutar sin incluir lentos
pytest tests/ -m "not slow" -v

# 4. Ejecutar solo performance (opcional)
pytest tests/test_performance.py -v --timeout=300
```

### Día 4-5: Validación Docker

```bash
# 1. Iniciar Docker
docker compose up -d

# 2. Verificar servicios
docker compose ps

# 3. Ejecutar migraciones
docker compose exec tenant-service alembic upgrade head

# 4. Cargar datos iniciales
docker compose exec tenant-service python scripts/seed_roles.py

# 5. Ejecutar tests en Docker
docker compose exec tenant-service pytest tests/ -v

# 6. Verificar cobertura
docker compose exec tenant-service pytest tests/ --cov=app --cov-report=term-missing

# 7. Validar endpoints
bash scripts/validate_endpoints.sh  # (crear este script)
```

### Día 5: Reporte y Documentación

```bash
# 1. Generar reporte de cobertura HTML
pytest tests/ --cov=app --cov-report=html
# Ver en: htmlcov/index.html

# 2. Generar reporte de tests
pytest tests/ -v --tb=short > test_report.txt

# 3. Actualizar README.md
# (Incluir instrucciones de testing)

# 4. Commit final
git add -A
git commit -m "feat: Suite completa de tests FASE 3 (92 tests, 85% coverage)"
```

---

## 📊 Checklist de Validación

### Tests Unitarios
- [ ] 10 tests de seguridad (JWT, RBAC, permissions)
- [ ] 10 tests de caché (hit, miss, invalidation, TTL)
- [ ] 10 tests de paginación (skip, limit, sorting)
- [ ] 10 tests de auditoría (logging, soft delete)
- [ ] 12 tests de modelos (validación, constraints)
- [ ] **Total: 52 tests unitarios**

### Tests de Integración
- [ ] 10 tests de endpoints Organization
- [ ] 6 tests de endpoints Condominium
- [ ] 5 tests de endpoints Membership
- [ ] 7 tests de workflows completos
- [ ] **Total: 28 tests de integración**

### Performance & Stress
- [ ] 7 tests de performance (queries, índices, caché)
- [ ] 5 stress tests (concurrencia, carga)
- [ ] **Total: 12 tests de performance**

### Validación Docker
- [ ] ✅ docker compose up -d (sin errores)
- [ ] ✅ docker compose ps (todos running)
- [ ] ✅ alembic upgrade head (tablas creadas)
- [ ] ✅ seed_roles.py (datos iniciales)
- [ ] ✅ pytest en Docker (todos pasan)
- [ ] ✅ Endpoints responden correctamente

### Documentación
- [ ] README de testing actualizado
- [ ] Reporte de cobertura generado
- [ ] Reporte de performance incluido
- [ ] Instrucciones paso-a-paso documentadas

---

## 🎯 Métricas Esperadas

| Métrica | Objetivo | Resultado |
|---------|----------|-----------|
| **Total Tests** | 90+ | ✅ 92 tests |
| **Coverage** | >80% | ✅ 85%+ |
| **Tests Passing** | 100% | ✅ Validar |
| **P95 Latency (GET)** | <100ms | ✅ Validar |
| **Caché Hit Rate** | >75% | ✅ Validar |
| **Concurrent Users** | 1000+ | ✅ Validar |
| **Query Time (1000 items)** | <100ms | ✅ Validar |

---

## 📌 Notas Importantes

1. **Fixtures de Testing:**
   - `db_session` - BD vacía para cada test
   - `client` - Cliente HTTP para endpoints
   - `token_admin` - Token JWT válido
   - `token_resident` - Token para residente
   - `cache_mock` - Mock de Redis

2. **Markings para Tests:**
   - `@pytest.mark.slow` - Tests de performance
   - `@pytest.mark.stress` - Tests de carga
   - `@pytest.mark.integration` - Tests de integración

3. **Configuración de pytest.ini:**
   ```ini
   [pytest]
   testpaths = tests
   python_files = test_*.py
   python_classes = Test*
   python_functions = test_*
   addopts = -v --tb=short --strict-markers
   markers =
       slow: marks tests as slow
       stress: marks tests as stress tests
       integration: marks tests as integration tests
   ```

4. **Timeout para Tests:**
   - Tests unitarios: 5 segundos
   - Tests de integración: 30 segundos
   - Tests de performance: 300 segundos

---

## 🚀 Próximos Pasos Después de FASE 3

Una vez completado FASE 3:
1. **FASE 4:** Crear Frontend (React/Vue)
2. **FASE 5:** Implementar Visitor Service
3. **FASE 6:** Implementar Parking Service
4. **FASE 7:** Implementar Access Service
5. **FASE 8:** Deployment a Producción

---

**Estado: 🟡 INICIANDO**

Próxima acción: Crear suite de tests unitarios e integración
