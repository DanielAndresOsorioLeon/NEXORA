# NEXORA - Plataforma de Gestión Residencial Inteligente

**NEXORA** es una plataforma SaaS moderna y escalable para la administración de conjuntos residenciales, con funcionalidades de control de acceso, gestión de parqueaderos, gestión de inquilinos y más.

> **Estado del Proyecto**: 🟢 En desarrollo activo  
> **Última actualización**: FASE 1 (Mejoras de Seguridad y Rendimiento) ✅ COMPLETADA  
> **Próximas fases**: Testing Backend → Docker Desktop → Frontend

---

## 📋 Tabla de Contenidos

- [Arquitectura](#arquitectura)
- [Microservicios](#microservicios)
- [Estado de Desarrollo](#estado-de-desarrollo)
- [Requisitos](#requisitos)
- [Instalación y Configuración](#instalación-y-configuración)
- [Desarrollo Local](#desarrollo-local)
- [Estructura de Directorios](#estructura-de-directorios)
- [Base de Datos](#base-de-datos)
- [API Gateway](#api-gateway)
- [Comandos Útiles](#comandos-útiles)

---

## 🚀 Estado de Desarrollo

### FASE 1: Mejoras de Seguridad y Rendimiento ✅ COMPLETADA

#### 1.1 Seguridad JWT + RBAC ✅
- Validación de tokens JWT en todos los endpoints
- Control RBAC (Role-Based Access Control) granular
- Verificación de acceso multi-tenant
- Soft delete para recuperabilidad de datos
- **Archivos:** `app/core/security.py`, `app/core/permissions.py`

#### 1.2 Redis Caching ✅
- Gestión de caché con Redis
- Invalidación de caché por patrón
- TTL configurable
- **Archivo:** `app/core/cache.py`

#### 1.3 Paginación Estándar ✅
- Respuestas paginadas con metadatos
- Límite máximo 100 items/página
- **Archivo:** `app/schemas/pagination.py`

#### 1.4 Índices de Base de Datos ✅
- Estrategia completa de índices para optimización
- SQL autogenerado para Alembic
- **Archivo:** `app/core/database_indexes.py`

#### 1.5 Soft Delete + Audit Logs ✅
- Mixin para soft delete en modelos
- Logging automático de cambios
- Comparación antes/después
- **Archivo:** `app/core/audit.py`

**Métricas:**
- Nuevos archivos: 7
- Líneas de código: ~1,350
- Endpoints securizados: 18/18
- Commits: 3

### FASE 1 Extra: Integración en Endpoints (Próximo)
- [ ] Aplicar @cached en endpoints GET
- [ ] Crear migraciones Alembic para índices
- [ ] Validar compilación sin errores

### FASE 2: Testing Backend (Próximo)
- [ ] Tests unitarios (security, permissions, cache)
- [ ] Tests de integración (endpoints)
- [ ] Validar cobertura >= 80%

### FASE 3: Docker Desktop (Después)
- [ ] Dockerfile optimizado
- [ ] docker-compose con PostgreSQL + Redis
- [ ] Networking entre servicios

### FASE 4: Frontend (Futuro)
- [ ] React/Vue setup
- [ ] Componentes base
- [ ] Integración con API

---

## 🏗️ Arquitectura

NEXORA utiliza una arquitectura de microservicios con los siguientes componentes:

| Componente | Tecnología | Propósito |
|-----------|-----------|----------|
| **Frontend** | Angular + TypeScript + SCSS | Interfaz de usuario PWA |
| **Backend** | Python + FastAPI | 5 microservicios independientes |
| **Base de Datos** | PostgreSQL | Almacenamiento con 5 esquemas segregados |
| **Cache** | Redis | Almacenamiento en memoria para sesiones |
| **Message Broker** | RabbitMQ | Cola de mensajes para eventos asíncronos |
| **API Gateway** | Nginx | Enrutamiento y equilibrio de carga |
| **Containerización** | Docker | Aislamiento y portabilidad |
| **Orquestación** | Docker Compose | Gestión de contenedores en desarrollo |

---

## 🎯 Microservicios

### 1. **Identity Service** (Puerto 8000)
- Autenticación y autorización
- Gestión de usuarios
- Tokens JWT
- Gestión de contraseñas con Argon2id
- **Esquema BD:** \identity\

### 2. **Tenant Service** (Puerto 8000)
- Gestión de conjuntos residenciales (tenants)
- Creación de organizaciones
- Configuración multi-tenant
- **Esquema BD:** \	enant\

### 3. **Residential Service** (Puerto 8000)
- Gestión de unidades residenciales
- Información de apartamentos y casas
- Registro de residentes
- **Esquema BD:** \esidential\

### 4. **Parking Service** (Puerto 8000)
- Gestión de espacios de parqueadero
- Control de asignación de lugares
- Registro de vehículos
- **Esquema BD:** \parking\

### 5. **Access Service** (Puerto 8000)
- Control de acceso físico
- Registro de entradas y salidas
- Gestión de permisos de acceso
- **Esquema BD:** \ccess\

---

## 📦 Requisitos

### Obligatorios
- **Docker**: v20.10 o superior
- **Docker Compose**: v2.0 o superior
- **Node.js**: v18 o superior (para el frontend)
- **npm**: v8 o superior

### Opcionales
- **Git**: Para control de versiones
- **VS Code**: Editor recomendado
- **PostgreSQL CLI**: Para gestión manual de BD (psql)

---

## 🚀 Instalación y Configuración

### 1. Clonar el Repositorio

\\\ash
git clone https://github.com/DanielAndresOsorioLeon/NEXORA.git
cd NEXORA
\\\

### 2. Configurar Variables de Entorno

Copia el archivo de ejemplo y personaliza tus credenciales:

\\\ash
cp .env.example .env
\\\

**Contenido de .env:**

\\\ash
# PostgreSQL
POSTGRES_DB=nexora_db
POSTGRES_USER=nexora
POSTGRES_PASSWORD=tu_contraseña_segura

# Conexión a Base de Datos
DATABASE_URL=postgresql+psycopg://nexora:tu_contraseña_segura@postgres:5432/nexora_db

# RabbitMQ
RABBITMQ_USER=nexora
RABBITMQ_PASSWORD=tu_contraseña_segura
\\\

⚠️ **IMPORTANTE:** Nunca commits el archivo \.env\ al repositorio. Siempre mantén credenciales reales fuera del control de versiones.

---

## 💻 Desarrollo Local

### Opción 1: Levantar Solo la Infraestructura (Backend + BD)

\\\ash
# Validar la configuración
docker compose config

# Construir las imágenes de los microservicios
docker compose build

# Iniciar todos los contenedores
docker compose up -d

# Verificar que todos estén corriendo
docker compose ps

# Ver logs en tiempo real
docker compose logs -f
\\\

### Opción 2: Levantar Frontend + Backend Completo

#### Terminal 1: Iniciar Infraestructura (Backend)
\\\ash
docker compose up -d
\\\

#### Terminal 2: Iniciar Frontend
\\\ash
cd frontend/nexora-web
npm install
npm start
\\\

---

## 🌐 URLs de Acceso Local

| Componente | URL | Descripción |
|-----------|-----|-----------|
| **Frontend** | http://localhost:4200 | Aplicación Angular |
| **API Gateway** | http://localhost:8080 | Punto de entrada de APIs |
| **Gateway Health** | http://localhost:8080/health | Estado del gateway |
| **Identity API** | http://localhost:8080/api/v1/identity/status | Servicio de Identidad |
| **Tenant API** | http://localhost:8080/api/v1/tenants/status | Servicio de Tenants |
| **Residential API** | http://localhost:8080/api/v1/residential/status | Servicio Residencial |
| **Parking API** | http://localhost:8080/api/v1/parking/status | Servicio de Parqueaderos |
| **Access API** | http://localhost:8080/api/v1/access/status | Servicio de Acceso |
| **RabbitMQ** | http://localhost:15672 | Panel de administración (usuario/contraseña en .env) |

---

## 📁 Estructura de Directorios

\\\
NEXORA/
│
├── frontend/
│   └── nexora-web/                    # Aplicación Angular
│       ├── src/
│       │   ├── app/                   # Componentes principales
│       │   ├── index.html
│       │   └── styles.scss
│       ├── proxy.conf.json            # Configuración de proxy a API Gateway
│       └── package.json
│
├── backend/
│   ├── identity-service/              # Autenticación y autorización
│   │   ├── app/
│   │   │   ├── main.py                # Punto de entrada FastAPI
│   │   │   ├── models/                # Modelos de BD (SQLAlchemy)
│   │   │   ├── schemas/               # Esquemas de solicitud/respuesta
│   │   │   ├── api/
│   │   │   │   └── v1/                # Endpoints v1
│   │   │   └── core/                  # Configuración central
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── tenant-service/                # Gestión de conjuntos residenciales
│   ├── residential-service/           # Gestión de unidades residenciales
│   ├── parking-service/               # Gestión de parqueaderos
│   └── access-service/                # Control de acceso
│
├── infrastructure/
│   ├── nginx/
│   │   └── default.conf               # Configuración del API Gateway
│   └── postgres/
│       └── init.sql                   # Scripts de inicialización de BD
│
├── documentation/
│   ├── architecture/                  # Documentación de arquitectura
│   ├── database/                      # Documentación de base de datos
│   └── api/                           # Documentación de APIs
│
├── scripts/                           # Scripts de utilidad
│
├── docker-compose.yml                 # Orquestación de contenedores
├── .env                               # Configuración de entorno (NO subir a git)
├── .env.example                       # Plantilla de configuración
├── .gitignore                         # Archivos ignorados por git
└── README.md                          # Este archivo
\\\

---

## 🗄️ Base de Datos

### Conexión a PostgreSQL

Desde la terminal, accede a la base de datos:

\\\ash
docker compose exec postgres psql -U nexora -d nexora_db
\\\

### Esquemas Disponibles

La base de datos está segmentada en 5 esquemas independientes:

\\\sql
SELECT schema_name
FROM information_schema.schemata
WHERE schema_name IN (
    'identity',
    'tenant',
    'residential',
    'parking',
    'access'
)
ORDER BY schema_name;
\\\

**Resultado esperado:**
\\\
 schema_name
─────────────
 access
 identity
 parking
 residential
 tenant
(5 rows)
\\\

### Salir de PostgreSQL

\\\sql
\\q
\\\

---

## 🚪 API Gateway (Nginx)

El API Gateway enruta las solicitudes a los microservicios correspondientes:

| Ruta | Destino | Servicio |
|------|---------|----------|
| \/api/v1/identity/*\ | identity-service:8000 | Identity Service |
| \/api/v1/tenants/*\ | tenant-service:8000 | Tenant Service |
| \/api/v1/residential/*\ | residential-service:8000 | Residential Service |
| \/api/v1/parking/*\ | parking-service:8000 | Parking Service |
| \/api/v1/access/*\ | access-service:8000 | Access Service |
| \/health\ | Gateway | Health Check |

---

## 🛠️ Comandos Útiles

### Ver Estado de los Contenedores

\\\ash
# Listar contenedores en ejecución
docker compose ps

# Listar todos los contenedores (incluyendo detenidos)
docker compose ps -a
\\\

### Visualizar Logs

\\\ash
# Logs de todos los servicios en tiempo real
docker compose logs -f

# Logs de un servicio específico
docker compose logs -f parking-service

# Últimas 50 líneas de un servicio
docker compose logs --tail 50 identity-service
\\\

### Detener y Reiniciar Servicios

\\\ash
# Detener todos los servicios (mantiene volúmenes)
docker compose down

# Detener y eliminar volúmenes (BORRA DATOS)
docker compose down -v

# Reiniciar todos los servicios
docker compose restart

# Reiniciar un servicio específico
docker compose restart parking-service

# Reconstruir y reiniciar después de cambios en código
docker compose up -d --build
\\\

### Acceder a Contenedores

\\\ash
# Acceder a la terminal de un contenedor
docker compose exec identity-service /bin/bash

# Ejecutar un comando en un contenedor
docker compose exec postgres psql -U nexora -d nexora_db
\\\

### Limpiar Recursos

\\\ash
# Eliminar imágenes no utilizadas
docker image prune -a

# Eliminar contenedores detenidos
docker container prune

# Limpiar todo (contenedores, imágenes, volúmenes)
docker system prune -a --volumes
\\\

---

## 🧪 Prueba Integral: Angular → Nginx → Python

Una vez que todos los servicios estén corriendo, prueba la integración:

### Desde PowerShell

\\\powershell
# Probar a través del API Gateway
Invoke-RestMethod http://localhost:8080/api/v1/parking/status

# Resultado esperado:
# {
#   "module": "parking",
#   "status": "operational"
# }
\\\

### Desde cURL

\\\ash
curl http://localhost:8080/api/v1/parking/status
\\\

### Flujo de Integración

1. ✅ Angular realiza solicitud HTTP a su proxy local
2. ✅ Proxy redirige a Nginx (API Gateway)
3. ✅ Nginx identifica el microservicio correspondiente
4. ✅ FastAPI procesa la solicitud
5. ✅ Respuesta JSON retorna a Angular

---

## 📝 Notas Importantes

- **Desarrollo**: Las contraseñas en \.env\ son de desarrollo. Nunca uses estos valores en producción.
- **Base de Datos**: Los volúmenes de Docker persisten datos entre reinicios. Para reiniciar desde cero, usa \docker compose down -v\.
- **Logs**: Siempre revisa los logs con \docker compose logs -f\ para diagnosticar problemas.
- **Proxy Angular**: El archivo \proxy.conf.json\ permite a Angular hacer solicitudes a \/api\ sin problemas de CORS.

---

## 🔗 Próximos Pasos

La siguiente fase incluirá:
- ✅ Implementar autenticación con JWT
- ✅ Crear esquemas de base de datos detallados
- ✅ Desarrollar interfaces de usuario en Angular
- ✅ Implementar validaciones y seguridad
- ✅ Crear pruebas unitarias e integración

---

## 📧 Contacto y Contribuciones

Para reportar problemas o contribuir, contacta a:
**Daniel Andrés Osorio León** - [@DanielAndresOsorioLeon](https://github.com/DanielAndresOsorioLeon)

---

**Última actualización:** Noviembre 2026
**Versión:** 1.0.0 (Fase 1)