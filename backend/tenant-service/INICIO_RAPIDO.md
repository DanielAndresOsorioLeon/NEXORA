"""
GUÍA DE INICIO RÁPIDO - TENANT SERVICE
========================================

📋 Tabla de Contenidos:
1. Requisitos previos
2. Instalación Local
3. Instalación con Docker
4. Primeros pasos
5. Verificación de la instalación
6. Troubleshooting
"""

# =============================================================================
# 1️⃣ REQUISITOS PREVIOS
# =============================================================================

# Sistema Operativo: Windows, macOS o Linux
# Python: 3.12+
# PostgreSQL: 15+ (si ejecutas localmente)
# Docker: 20.10+ (si usas Docker)
# Git: 2.30+

# =============================================================================
# 2️⃣ INSTALACIÓN LOCAL
# =============================================================================

# Paso 1: Clonar el repositorio
git clone https://github.com/DanielAndresOsorioLeon/NEXORA.git
cd NEXORA/backend/tenant-service

# Paso 2: Crear entorno virtual
python -m venv venv

# En Windows:
venv\Scripts\activate
# En macOS/Linux:
source venv/bin/activate

# Paso 3: Instalar dependencias
pip install -r requirements.txt

# Paso 4: Configurar variables de entorno
cp .env.example .env

# Editar .env si es necesario:
# - DATABASE_URL debe apuntar a tu PostgreSQL
# - JWT_SECRET_KEY debe ser una clave segura (cambiar en producción)

# Paso 5: Crear base de datos (si no existe)
# Conectar a PostgreSQL:
psql -U postgres
CREATE DATABASE nexora_db;
\q

# Paso 6: Ejecutar migraciones
alembic upgrade head

# Paso 7: Sembar datos iniciales
python -m scripts.seed_roles

# Paso 8: Ejecutar servicio
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# El servicio estará disponible en:
# http://localhost:8000/health
# http://localhost:8000/docs (Swagger UI)

# =============================================================================
# 3️⃣ INSTALACIÓN CON DOCKER
# =============================================================================

# Desde el directorio raíz del proyecto (C:\ERP_NEXORA):

# Paso 1: Build del servicio
docker compose build tenant-service

# Paso 2: Iniciar todos los servicios
docker compose up -d

# Paso 3: Esperar a que PostgreSQL esté listo (10-15 segundos)
# Verificar que postgres esté healthy:
docker compose ps

# Paso 4: Ejecutar migraciones
docker compose exec tenant-service alembic upgrade head

# Paso 5: Sembar datos iniciales
docker compose exec tenant-service python -m scripts.seed_roles

# Verificar que todo esté funcionando:
docker compose logs tenant-service

# El servicio estará disponible en:
# http://localhost:8080/api/v1/tenants/health
# http://localhost:8080/api/v1/tenants/docs (a través de Nginx)

# =============================================================================
# 4️⃣ PRIMEROS PASOS
# =============================================================================

# Verificar que el servicio esté activo
curl http://localhost:8000/health
# Respuesta esperada: {"status":"ok","service":"NEXORA Tenant Service",...}

# Ver documentación interactiva
# Abrir en navegador: http://localhost:8000/docs

# Crear una Organización
curl -X POST http://localhost:8000/api/v1/tenants/organizations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Mi Empresa",
    "slug": "mi-empresa",
    "organization_type": "COMPANY",
    "contact_email": "contact@empresa.com"
  }'

# Listar Organizaciones
curl http://localhost:8000/api/v1/tenants/organizations

# Crear un Conjunto
curl -X POST http://localhost:8000/api/v1/tenants/condominiums \
  -H "Content-Type: application/json" \
  -d '{
    "organization_id": "UUID-DE-LA-ORG-CREADA",
    "name": "Conjunto Los Andes",
    "slug": "conjunto-andes",
    "condominium_type": "APARTMENT",
    "total_units": 50,
    "total_parkings": 60
  }'

# =============================================================================
# 5️⃣ VERIFICACIÓN DE LA INSTALACIÓN
# =============================================================================

# Verificar que FastAPI está escuchando
netstat -an | grep 8000  # Windows
lsof -i :8000             # macOS/Linux

# Verificar que PostgreSQL está accesible
psql -U nexora -d nexora_db -h localhost

# Verificar que las tablas se crearon
\dt tenant.*

# Verificar que los roles se sembraron
SELECT code, name FROM tenant.roles ORDER BY code;

# Listar permisos
SELECT code, description FROM tenant.permissions ORDER BY code;

# =============================================================================
# 6️⃣ TROUBLESHOOTING
# =============================================================================

# PROBLEMA: "Connection refused" al conectar a PostgreSQL
# SOLUCIÓN:
# - Verificar que PostgreSQL esté corriendo
# - Verificar DATABASE_URL en .env
# - Asegurarse que el usuario/contraseña son correctos

# PROBLEMA: "Module 'app' not found"
# SOLUCIÓN:
# - Asegurarse de estar en el directorio correcto
# - Verificar que el venv esté activado
# - Reinstalar dependencias: pip install -r requirements.txt

# PROBLEMA: "Port 8000 already in use"
# SOLUCIÓN:
# - Cambiar puerto: uvicorn app.main:app --port 8001
# - O matar proceso usando puerto 8000

# PROBLEMA: Migraciones fallan
# SOLUCIÓN:
# - Verificar que la BD existe
# - Verificar DATABASE_URL
# - Ver logs: docker compose logs tenant-service

# PROBLEMA: "No such table: tenant.organizations"
# SOLUCIÓN:
# - Ejecutar migraciones: alembic upgrade head
# - Verificar que el esquema 'tenant' se creó

# =============================================================================
# ÚTILES COMANDOS
# =============================================================================

# Ver logs en tiempo real (Docker)
docker compose logs -f tenant-service

# Acceder a PostgreSQL en el contenedor
docker compose exec postgres psql -U nexora -d nexora_db

# Ver contenedores en ejecución
docker compose ps

# Detener servicios
docker compose down

# Reiniciar servicio específico
docker compose restart tenant-service

# Ver variables de entorno
docker compose exec tenant-service printenv | grep APP

# Ejecutar shell en el contenedor
docker compose exec tenant-service bash

# =============================================================================
# ENDPOINTS PRINCIPALES
# =============================================================================

POST   /api/v1/tenants/organizations
GET    /api/v1/tenants/organizations
GET    /api/v1/tenants/organizations/{id}
PATCH  /api/v1/tenants/organizations/{id}
DELETE /api/v1/tenants/organizations/{id}

POST   /api/v1/tenants/condominiums
GET    /api/v1/tenants/condominiums
GET    /api/v1/tenants/condominiums/{id}
PATCH  /api/v1/tenants/condominiums/{id}
DELETE /api/v1/tenants/condominiums/{id}

POST   /api/v1/tenants/memberships/organizations
GET    /api/v1/tenants/memberships/organizations/{user_id}
PATCH  /api/v1/tenants/memberships/organizations/{id}
DELETE /api/v1/tenants/memberships/organizations/{id}

POST   /api/v1/tenants/memberships/condominiums
GET    /api/v1/tenants/memberships/condominiums/{user_id}
PATCH  /api/v1/tenants/memberships/condominiums/{id}
DELETE /api/v1/tenants/memberships/condominiums/{id}

# =============================================================================
# RECURSOS ADICIONALES
# =============================================================================

# Documentación Completa:
# file: backend/tenant-service/README.md

# Resumen del Sprint:
# file: backend/tenant-service/SPRINT_2_2_RESUMEN.md

# Configuración de ejemplo:
# file: backend/tenant-service/.env.example

# Código fuente:
# file: backend/tenant-service/app/

# =============================================================================
# SOPORTE
# =============================================================================

# Para más información, consulta:
# 1. README.md en el directorio del servicio
# 2. Documentación Swagger: /docs
# 3. Issues en GitHub
# 4. Equipo de desarrollo

# ¡Felicidades! 🎉
# El Tenant Service está listo para usar.
# Próximo paso: Integración con otros microservicios.
