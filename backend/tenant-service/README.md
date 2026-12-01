# 🏢 NEXORA Tenant Service

## Descripción

Servicio de gestión de **Tenants** (Organizaciones y Conjuntos Residenciales) para la plataforma NEXORA. Este servicio es responsable de:

- **Crear y gestionar organizaciones** (empresas o condominios independientes)
- **Crear y gestionar conjuntos residenciales** (Conjuntos, edificios, desarrollos)
- **Administrar membresías** de usuarios en organizaciones y conjuntos
- **Gestionar roles y permisos** del sistema

## 🏗️ Arquitectura

### Modelos Principales

```
Organization (Organización)
├── organization_type: COMPANY | INDEPENDENT
├── condominiums: [Condominium]
└── members: [UserOrganization]

Condominium (Conjunto Residencial)
├── organization_id (FK)
├── condominium_type: APARTMENT | HOUSE | MIXED
└── residents: [UserCondominium]

UserOrganization (Membresía en Organización)
├── user_id (Identity Service)
├── organization_id (FK)
├── role_id (FK)
└── status: PENDING | ACTIVE | SUSPENDED | INACTIVE

UserCondominium (Membresía en Conjunto)
├── user_id (Identity Service)
├── condominium_id (FK)
├── role_id (FK)
└── parking_slots: JSON

Role (Rol)
├── code: SUPER_ADMIN | COMPANY_ADMIN | INDEPENDENT_ADMIN | CONDO_ADMIN | SECURITY_GUARD | RESIDENT
├── scope: PLATFORM | ORGANIZATION | CONDOMINIUM
└── permissions: [Permission]

Permission (Permiso)
└── code: organization.create | condominium.read | ...
```

## 📡 Endpoints API

### Organizaciones

```http
POST   /api/v1/tenants/organizations          # Crear organización
GET    /api/v1/tenants/organizations          # Listar organizaciones
GET    /api/v1/tenants/organizations/{id}     # Obtener organización
PATCH  /api/v1/tenants/organizations/{id}     # Actualizar
DELETE /api/v1/tenants/organizations/{id}     # Eliminar (desactivar)
```

### Conjuntos Residenciales

```http
POST   /api/v1/tenants/condominiums           # Crear conjunto
GET    /api/v1/tenants/condominiums           # Listar conjuntos
GET    /api/v1/tenants/condominiums/{id}      # Obtener conjunto
PATCH  /api/v1/tenants/condominiums/{id}      # Actualizar
DELETE /api/v1/tenants/condominiums/{id}      # Eliminar (desactivar)
```

### Membresías

```http
# Organizaciones
POST   /api/v1/tenants/memberships/organizations           # Crear membresía
GET    /api/v1/tenants/memberships/organizations/{user_id} # Listar membresías
PATCH  /api/v1/tenants/memberships/organizations/{id}      # Actualizar
DELETE /api/v1/tenants/memberships/organizations/{id}      # Eliminar

# Conjuntos
POST   /api/v1/tenants/memberships/condominiums            # Crear membresía
GET    /api/v1/tenants/memberships/condominiums/{user_id}  # Listar membresías
PATCH  /api/v1/tenants/memberships/condominiums/{id}       # Actualizar
DELETE /api/v1/tenants/memberships/condominiums/{id}       # Eliminar
```

## 🔐 Roles y Permisos

### Roles Disponibles

| Rol | Alcance | Descripción |
|-----|---------|-------------|
| **SUPER_ADMIN** | PLATFORM | Administrador de plataforma con acceso total |
| **COMPANY_ADMIN** | ORGANIZATION | Administrador empresarial de una organización |
| **INDEPENDENT_ADMIN** | ORGANIZATION | Administrador de copropiedad independiente |
| **CONDO_ADMIN** | CONDOMINIUM | Administrador de un conjunto |
| **SECURITY_GUARD** | CONDOMINIUM | Vigilante del conjunto |
| **RESIDENT** | CONDOMINIUM | Residente del conjunto |

### Permisos

- `organization.create` - Crear organizaciones
- `organization.read` - Consultar organizaciones
- `condominium.create` - Crear conjuntos
- `condominium.read` - Consultar conjuntos
- `membership.create` - Crear membresías
- `membership.read` - Consultar membresías
- `parking.manage` - Administrar parqueaderos
- `access.manage` - Administrar accesos

## 🚀 Instalación y Configuración

### Requisitos

- Python 3.12+
- PostgreSQL 15+
- Docker y Docker Compose

### Variables de Entorno

```bash
# .env
APP_NAME=NEXORA Tenant Service
APP_ENV=development
DEBUG=true

DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/nexora_db

JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
JWT_ISSUER=nexora-identity

PLATFORM_ADMIN_EMAILS=admin@nexora.local
CORS_ORIGINS=http://localhost,http://localhost:3000
```

### Instalación Local

```bash
# Clonar repositorio
git clone https://github.com/DanielAndresOsorioLeon/NEXORA.git
cd NEXORA/backend/tenant-service

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env

# Ejecutar migraciones
alembic upgrade head

# Sembar datos iniciales
python -m scripts.seed_roles

# Ejecutar servicio
uvicorn app.main:app --reload
```

### Instalación con Docker

```bash
# Desde el directorio raíz del proyecto
docker compose build tenant-service

docker compose up -d

# Ejecutar migraciones en el contenedor
docker compose exec tenant-service alembic upgrade head

# Sembar datos iniciales
docker compose exec tenant-service python -m scripts.seed_roles
```

## 📊 Migraciones de Base de Datos

### Crear una nueva migración

```bash
docker compose exec tenant-service alembic revision --autogenerate -m "descripción del cambio"
```

### Aplicar migraciones

```bash
# Upgrade
docker compose exec tenant-service alembic upgrade head

# Downgrade (úlltima versión)
docker compose exec tenant-service alembic downgrade -1
```

## 📝 Ejemplos de Uso

### Crear una Organización

```bash
curl -X POST http://localhost:8080/api/v1/tenants/organizations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corporation",
    "slug": "acme-corp",
    "description": "Empresa de tecnología",
    "organization_type": "COMPANY",
    "nit": "123456789",
    "contact_email": "contact@acme.com",
    "contact_phone": "+57 1 1234567"
  }'
```

### Crear un Conjunto

```bash
curl -X POST http://localhost:8080/api/v1/tenants/condominiums \
  -H "Content-Type: application/json" \
  -d '{
    "organization_id": "uuid-of-organization",
    "name": "Conjunto Residencial Los Andes",
    "slug": "conjunto-andes",
    "description": "Conjunto de 50 apartamentos",
    "condominium_type": "APARTMENT",
    "address": "Carrera 5 #10-25",
    "city": "Bogotá",
    "state": "Cundinamarca",
    "zip_code": "110111",
    "admin_name": "Juan Pérez",
    "admin_email": "juan@conjunto.com",
    "total_units": 50,
    "total_parkings": 60
  }'
```

### Crear Membresía

```bash
curl -X POST http://localhost:8080/api/v1/tenants/memberships/organizations \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "uuid-of-user",
    "organization_id": "uuid-of-organization",
    "role_id": "uuid-of-role",
    "status": "ACTIVE"
  }'
```

## 🔗 Integración con Otros Servicios

### Identity Service
- Validar usuarios usando user_id
- Obtener información de autenticación

### Residential Service
- Listar unidades del conjunto
- Gestionar información de las unidades

### Parking Service
- Consultar parqueaderos del conjunto
- Validar asignaciones de parking

### Access Service
- Crear listados de acceso
- Gestionar permisos de entrada

## 📚 Documentación Interactiva

La documentación de Swagger está disponible en:

```
Local:  http://localhost:8000/docs
Docker: http://localhost:8080/api/v1/tenants/docs
```

## 🧪 Pruebas

```bash
# Ejecutar todas las pruebas
pytest

# Ejecutar con cobertura
pytest --cov=app

# Ejecutar pruebas específicas
pytest tests/test_organizations.py -v
```

## 📋 Convenciones

- **Esquema PostgreSQL**: `tenant` (aislado de otros servicios)
- **Formato ID**: UUID v4
- **Formato fechas**: ISO 8601 (UTC)
- **Validación**: Pydantic v2
- **Autenticación**: JWT (Bearer token)

## 🔄 Flujo de Autorización

1. Usuario autentica en **Identity Service**
2. Recibe JWT token
3. Envía token en header `Authorization: Bearer <token>`
4. **Tenant Service** valida el token
5. Verifica membresía del usuario
6. Valida permisos según rol
7. Ejecuta acción si está autorizado

## 📞 Soporte

Para reportar problemas o sugerencias:
- Crear un issue en GitHub
- Contactar al equipo de desarrollo

## 📄 Licencia

Este proyecto está bajo licencia MIT. Ver archivo `LICENSE` para más detalles.

---

**Última actualización**: 2024
**Versión**: 1.0.0
**Estado**: En desarrollo
