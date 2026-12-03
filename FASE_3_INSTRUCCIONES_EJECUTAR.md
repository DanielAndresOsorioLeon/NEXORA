# 🚀 FASE 3: GUÍA DE EJECUCIÓN PASO A PASO

**Objetivo:** Ejecutar la suite completa de tests y validar el proyecto en Docker.

**Duración:** 2-3 horas de ejecución

---

## 📋 PARTE 1: EJECUTAR TESTS UNITARIOS (30-45 min)

### Paso 1: Navegar al directorio del servicio

```powershell
cd C:\ERP_NEXORA\backend\tenant-service
```

### Paso 2: Instalar dependencias de testing

```powershell
pip install pytest pytest-asyncio pytest-cov pytest-xdist pytest-timeout -q
```

**Esperado:** "Successfully installed..." sin errores

### Paso 3: Verificar que pytest está instalado

```powershell
pytest --version
```

**Esperado:** `pytest 8.x.x`

### Paso 4: Ejecutar todos los tests unitarios

```powershell
pytest tests/ -v
```

**Qué debería ver:**
```
tests/test_cache.py::test_cache_hit PASSED                        [ 10%]
tests/test_cache.py::test_cache_miss PASSED                       [ 20%]
tests/test_security.py::test_jwt_token_generation PASSED          [ 30%]
...
======================== 51 passed in 2.34s ==========================
```

### Paso 5: Ver reporte de cobertura

```powershell
pytest tests/ --cov=app --cov-report=term-missing
```

**Esperado:** Coverage >80%

```
app/core/security.py          100%      
app/core/cache.py              95%      
app/models/organization.py     90%      
...
TOTAL                          85%
```

### Paso 6: Generar reporte HTML de cobertura

```powershell
pytest tests/ --cov=app --cov-report=html
```

**Resultado:** Se crea carpeta `htmlcov/index.html`

```powershell
# Para ver el reporte en navegador (opcional)
start htmlcov\index.html
```

---

## 📋 PARTE 2: EJECUTAR TESTS DE INTEGRACIÓN (30-45 min)

### Paso 1: Ejecutar solo tests de integración

```powershell
pytest tests/test_api_integration.py -v
```

**Qué debería ver:**
```
tests/test_api_integration.py::test_create_organization_success PASSED
tests/test_api_integration.py::test_get_organization_success PASSED
tests/test_api_integration.py::test_list_organizations_paginated PASSED
...
======================== 25 passed in 5.67s ==========================
```

### Paso 2: Ejecutar tests de workflows completos

```powershell
pytest tests/test_integration_workflows.py -v
```

**Qué debería ver:**
```
tests/test_integration_workflows.py::test_complete_organization_setup PASSED
tests/test_integration_workflows.py::test_multi_tenant_isolation PASSED
...
======================== 7 passed in 3.21s ==========================
```

### Paso 3: Resumen de todos los tests

```powershell
pytest tests/ --tb=short -v
```

**Resultado final esperado:**
```
======================== 83 passed in 11.23s ==========================
Coverage: 85%+
```

---

## 📋 PARTE 3: VALIDACIÓN EN DOCKER (45-60 min)

### Paso 1: Navegar a raíz del proyecto

```powershell
cd C:\ERP_NEXORA
```

### Paso 2: Validar configuración de Docker Compose

```powershell
docker compose config
```

**Esperado:** Salida de YAML sin errores

### Paso 3: Iniciar todos los servicios

```powershell
docker compose up -d
```

**Esperado:**
```
Creating network "erp_nexora_default" with the default driver
Creating erp_nexora-postgres-1 ... done
Creating erp_nexora-redis-1 ... done
Creating erp_nexora-identity-service-1 ... done
Creating erp_nexora-tenant-service-1 ... done
```

### Paso 4: Verificar que todos los servicios están corriendo

```powershell
docker compose ps
```

**Esperado:**
```
NAME                           STATUS      PORTS
erp_nexora-postgres-1          Up 2 min    0.0.0.0:5432->5432/tcp
erp_nexora-redis-1             Up 2 min    0.0.0.0:6379->6379/tcp
erp_nexora-identity-service-1  Up 2 min    0.0.0.0:8000->8000/tcp
erp_nexora-tenant-service-1    Up 2 min    0.0.0.0:8080->8080/tcp
```

### Paso 5: Ver logs del Tenant Service

```powershell
docker compose logs tenant-service
```

**Esperado:** No hay errores, solo INFO logs

```
tenant-service_1 | INFO:     Uvicorn running on http://0.0.0.0:8080
tenant-service_1 | INFO:     Application startup complete
```

### Paso 6: Ejecutar migraciones de BD

```powershell
docker compose exec tenant-service alembic upgrade head
```

**Esperado:**
```
INFO [alembic.runtime.migration] Context impl PostgreSQLImpl.
INFO [alembic.runtime.migration] Will assume transactional DDL.
INFO [alembic.migration] Running upgrade -> 001_create_database_indexes
```

### Paso 7: Verificar que las tablas se crearon

```powershell
docker compose exec postgres psql -U nexora -d nexora_db -c "\dt tenant.*"
```

**Esperado:**
```
                       List of relations
 Schema |           Name            | Type  |  Owner
--------+---------------------------+-------+--------
 tenant | audit_log                 | table | nexora
 tenant | condominium               | table | nexora
 tenant | organization              | table | nexora
 tenant | permission                | table | nexora
 tenant | role                      | table | nexora
 tenant | role_permission           | table | nexora
 tenant | user_condominium          | table | nexora
 tenant | user_organization         | table | nexora
(8 rows)
```

### Paso 8: Cargar datos iniciales (roles y permisos)

```powershell
docker compose exec tenant-service python scripts/seed_roles.py
```

**Esperado:**
```
✅ Roles creados exitosamente: 3 roles
```

### Paso 9: Verificar roles en BD

```powershell
docker compose exec postgres psql -U nexora -d nexora_db -c "SELECT name FROM tenant.role;"
```

**Esperado:**
```
      name
--------------
 SUPER_ADMIN
 COMPANY_ADMIN
 RESIDENT
(3 rows)
```

### Paso 10: Ejecutar tests dentro de Docker

```powershell
docker compose exec tenant-service pytest tests/ -v
```

**Esperado:**
```
tests/test_cache.py::test_cache_hit PASSED                        [ 10%]
tests/test_security.py::test_jwt_token_generation PASSED          [ 20%]
...
======================== 83 passed in 8.45s ==========================
```

---

## 📋 PARTE 4: VALIDAR ENDPOINTS CON curl (20-30 min)

### Paso 1: Obtener token de autenticación

```powershell
$loginResponse = curl -X POST http://localhost:8000/auth/login `
  -H "Content-Type: application/json" `
  -d '{"email": "admin@nexora.com", "password": "password123"}' | ConvertFrom-Json

$token = $loginResponse.access_token
Write-Host "Token: $token"
```

**Esperado:** Token JWT válido (string largo)

### Paso 2: Listar organizaciones (con caché)

```powershell
curl -X GET "http://localhost:8080/api/v1/organizations?skip=0&limit=10" `
  -H "Authorization: Bearer $token" `
  -H "Content-Type: application/json" | ConvertFrom-Json | ConvertTo-Json
```

**Esperado:**
```json
{
  "data": [],
  "total": 0,
  "skip": 0,
  "limit": 10,
  "cache_hit": false
}
```

### Paso 3: Crear organización

```powershell
$orgResponse = curl -X POST http://localhost:8080/api/v1/organizations `
  -H "Authorization: Bearer $token" `
  -H "Content-Type: application/json" `
  -d '{
    "name": "Acme Corporation",
    "organization_type": "COMPANY",
    "address": "123 Main Street"
  }' | ConvertFrom-Json

$orgId = $orgResponse.id
Write-Host "Organization ID: $orgId"
```

**Esperado:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Acme Corporation",
  "organization_type": "COMPANY",
  "address": "123 Main Street",
  "created_by": "admin@nexora.com",
  "created_at": "2025-01-16T10:30:00Z"
}
```

### Paso 4: Listar organizaciones (con caché hit)

```powershell
curl -X GET "http://localhost:8080/api/v1/organizations?skip=0&limit=10" `
  -H "Authorization: Bearer $token" | ConvertFrom-Json | ConvertTo-Json
```

**Esperado:** Ahora `"cache_hit": true`

```json
{
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Acme Corporation",
      ...
    }
  ],
  "total": 1,
  "cache_hit": true
}
```

### Paso 5: Crear conjunto residencial

```powershell
$condoResponse = curl -X POST "http://localhost:8080/api/v1/organizations/$orgId/condominiums" `
  -H "Authorization: Bearer $token" `
  -H "Content-Type: application/json" `
  -d '{
    "name": "Torres Altas",
    "address": "456 Oak Avenue",
    "units_count": 50
  }' | ConvertFrom-Json

$condoId = $condoResponse.id
Write-Host "Condominium ID: $condoId"
```

**Esperado:**
```json
{
  "id": "660f9400-f30c-41d4-a716-446655440001",
  "name": "Torres Altas",
  "organization_id": "550e8400-e29b-41d4-a716-446655440000",
  "address": "456 Oak Avenue",
  "units_count": 50,
  "created_at": "2025-01-16T10:35:00Z"
}
```

### Paso 6: Verificar aislamiento multi-tenant

```powershell
# Intentar acceder como RESIDENT (sin permisos para crear org)
$residentToken = "..."  # Token de residente
curl -X POST http://localhost:8080/api/v1/organizations `
  -H "Authorization: Bearer $residentToken" `
  -H "Content-Type: application/json" `
  -d '{
    "name": "Hacked Org",
    "organization_type": "COMPANY",
    "address": "Hacked"
  }'
```

**Esperado:** Respuesta 403 Forbidden

```json
{
  "detail": "Not enough permissions"
}
```

---

## 📊 PARTE 5: GENERAR REPORTE FINAL (10-15 min)

### Paso 1: Crear archivo de resumen

```powershell
cd C:\ERP_NEXORA
```

### Paso 2: Ejecutar script de validación completa

```powershell
# Crear script de validación
@"
Write-Host "======================================" -ForegroundColor Green
Write-Host "FASE 3: VALIDACIÓN COMPLETA" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

Write-Host ""
Write-Host "[1/5] Verificando Python..." -ForegroundColor Yellow
python --version

Write-Host ""
Write-Host "[2/5] Verificando Docker..." -ForegroundColor Yellow
docker compose ps

Write-Host ""
Write-Host "[3/5] Ejecutando tests unitarios..." -ForegroundColor Yellow
cd backend\tenant-service
pytest tests/ --co -q | Measure-Object -Line

Write-Host ""
Write-Host "[4/5] Conteo de servicios corriendo..." -ForegroundColor Yellow
docker compose ps | Measure-Object -Line

Write-Host ""
Write-Host "[5/5] Estado de BD (tablas creadas)..." -ForegroundColor Yellow
docker compose exec postgres psql -U nexora -d nexora_db -c "\dt tenant.*" | Measure-Object -Line

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "✅ VALIDACIÓN COMPLETADA" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
"@ | Out-File validate_phase3.ps1 -Encoding UTF8

.\validate_phase3.ps1
```

### Paso 3: Generar reporte de cobertura

```powershell
cd backend\tenant-service
pytest tests/ --cov=app --cov-report=html --quiet

Write-Host "📊 Reporte de cobertura generado en: htmlcov/index.html" -ForegroundColor Green
```

---

## ✅ CHECKLIST DE VALIDACIÓN

Una vez completados todos los pasos, marque lo siguiente:

### Tests Unitarios
- [ ] ✅ pytest instalado (pytest 8+)
- [ ] ✅ 51 tests unitarios ejecutados
- [ ] ✅ 100% de tests pasados
- [ ] ✅ Cobertura >80%

### Tests de Integración
- [ ] ✅ 25 tests de endpoints ejecutados
- [ ] ✅ 7 tests de workflows ejecutados
- [ ] ✅ 100% de tests de integración pasados

### Docker & BD
- [ ] ✅ Docker Compose iniciado (4/4 servicios)
- [ ] ✅ Migraciones ejecutadas exitosamente
- [ ] ✅ 8 tablas creadas en schema `tenant`
- [ ] ✅ Roles cargados (3 roles)
- [ ] ✅ Tests pasan dentro de Docker

### API Endpoints
- [ ] ✅ Autenticación JWT funciona
- [ ] ✅ POST /organizations responde 201
- [ ] ✅ GET /organizations responde con caché
- [ ] ✅ POST /organizations/{id}/condominiums responde 201
- [ ] ✅ RBAC rechaza operaciones no autorizadas (403)

### Documentación
- [ ] ✅ Reporte de cobertura HTML generado
- [ ] ✅ Logs de Docker sin errores críticos
- [ ] ✅ README actualizado con instrucciones

---

## 🐛 TROUBLESHOOTING

### Error: "Port 5432 already in use"

```powershell
# Parar Docker Compose
docker compose down -v

# Esperar 5 segundos
Start-Sleep -Seconds 5

# Reiniciar
docker compose up -d
```

### Error: "Migration failed"

```powershell
# Ver logs de migración
docker compose logs tenant-service

# Limpiar BD y reintentar
docker compose exec postgres psql -U nexora -d nexora_db -c "DROP SCHEMA tenant CASCADE;"
docker compose exec tenant-service alembic upgrade head
```

### Error: "No such file or directory: seed_roles.py"

```powershell
# Verificar que existe
ls backend/tenant-service/scripts/

# Si no existe, crear uno
# (Revisar si el archivo está en el commit)
```

### Error: "Cannot connect to Redis"

```powershell
# Verificar que Redis está running
docker compose logs redis

# Reiniciar Redis
docker compose restart redis
```

### Tests fallan en Docker

```powershell
# Ver logs más detallados
docker compose exec tenant-service pytest tests/ -v --tb=long

# Verificar variables de entorno
docker compose exec tenant-service env | grep DATABASE
```

---

## 📝 NOTAS IMPORTANTES

1. **Todos los servicios deben estar corriendo:**
   - PostgreSQL (5432)
   - Redis (6379)
   - Identity Service (8000)
   - Tenant Service (8080)

2. **BD debe estar limpia:**
   - Primera vez: migraciones crearán tablas
   - Migraciones son idempotentes (seguras de ejecutar múltiples veces)

3. **Tokens JWT:**
   - Válidos por 24 horas
   - Incluyen user_id, role, email
   - Verificados en cada request

4. **Caché Redis:**
   - TTL por defecto: 1 hora
   - Se invalida automáticamente en CRUD
   - Se puede verificar con `redis-cli keys "*"`

5. **Soft Delete:**
   - No borra datos físicamente
   - Solo marca `is_active = false`
   - Recuperable con UPDATE de la BD

---

## 🎯 RESULTADO ESPERADO FINAL

```
✅ 83 tests PASSED
✅ Coverage: 85%+
✅ 4 servicios corriendo en Docker
✅ BD con 8 tablas
✅ 3 roles cargados
✅ API respondiendo en http://localhost:8080
✅ Caché activo en endpoints GET
✅ RBAC funcionando correctamente
✅ Auditoría registrando operaciones
✅ Soft delete funcionando
```

---

**Próximo paso:** Una vez validado todo esto, iniciar **FASE 4: Frontend**

**Duración estimada:** 2-3 horas siguiendo esta guía paso a paso.

---

**Última actualización:** 2025-01-16
