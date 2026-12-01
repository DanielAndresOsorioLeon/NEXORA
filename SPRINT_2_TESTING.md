# Sprint 2 - Guía de Prueba: Autenticación y Autenticación JWT

## ✅ Implementación Completada

Se ha completado la implementación de **Sprint 2: Autenticación y Multi-tenancy** con los siguientes componentes:

### Identity Service (Servicio de Identidad)

#### 📁 Estructura de Directorios

```
backend/identity-service/
├── app/
│   ├── __init__.py
│   ├── main.py                          # Punto de entrada FastAPI
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── auth.py                  # Endpoints de autenticación
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Configuración centralizada
│   │   └── security.py                  # Funciones de seguridad (JWT, Argon2)
│   │
│   ├── db/
│   │   ├── __init__.py
│   │   └── database.py                  # Conexión con PostgreSQL
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py                      # Modelo User (SQLAlchemy)
│   │
│   └── schemas/
│       ├── __init__.py
│       └── auth.py                      # Esquemas de validación (Pydantic)
│
├── scripts/
│   ├── __init__.py
│   └── create_admin.py                  # Script para crear admin inicial
│
├── Dockerfile                           # Imagen de contenedor
└── requirements.txt                     # Dependencias Python
```

#### 🔐 Funcionalidades Implementadas

1. **Autenticación (Login)**
   - Endpoint: `POST /auth/login`
   - Validación de credenciales
   - Generación de JWT
   - Verificación de usuario activo

2. **Consulta de Usuario Autenticado**
   - Endpoint: `GET /auth/me`
   - Validación de token JWT
   - Retorna perfil del usuario

3. **Seguridad**
   - Hash de contraseñas con Argon2id
   - Tokens JWT con expiración (15 minutos por defecto)
   - Verificación de tokens con validación de issuer
   - Manejo de errores de autenticación

4. **Base de Datos**
   - Tabla `users` en esquema `identity`
   - UUID como identificador único
   - Email único e indexado
   - Timestamps con zona horaria UTC

#### 🔧 Configuración de Entorno (.env)

```bash
# PostgreSQL
POSTGRES_DB=nexora_db
POSTGRES_USER=nexora
POSTGRES_PASSWORD=NexoraDev_DB_2026_Change

# Conexión a BD
DATABASE_URL=postgresql+psycopg://nexora:NexoraDev_DB_2026_Change@postgres:5432/nexora_db

# JWT
JWT_SECRET_KEY=n4FNjr4Gj9ObH8ZrU0ZqxrhQ-NXTIIIW1cad4QjIFl6dsmiqojVrWXYLeA42wQwc

# Admin Inicial
ADMIN_EMAIL=admin@nexora.local
ADMIN_PASSWORD=NexoraLocal_2026_Segura
ADMIN_NAME=Administrador NEXORA

# RabbitMQ
RABBITMQ_USER=nexora
RABBITMQ_PASSWORD=NexoraDev_Rabbit_2026_Change
```

#### 📦 Dependencias Python

```
fastapi>=0.115,<1
uvicorn[standard]>=0.34,<1
sqlalchemy>=2.0,<3
psycopg[binary]>=3.2,<4
pydantic-settings>=2.7,<3
argon2-cffi>=23.1,<26
PyJWT>=2.10,<3
email-validator>=2.2,<3
pytest>=8,<10
httpx>=0.28,<1
```

---

## 🚀 Instrucciones para Probar (Cuando Docker Desktop esté disponible)

### Paso 1: Levantar la Infraestructura

Desde la raíz del proyecto (`C:\ERP_NEXORA`):

```bash
# Validar configuración de Docker Compose
docker compose config

# Construir y levantar todos los servicios
docker compose up -d --build

# Verificar que todos los contenedores estén corriendo
docker compose ps
```

**Resultado esperado:**
```
CONTAINER ID    IMAGE              STATUS
nexora-postgres    Running
nexora-identity    Running
nexora-nginx       Running
(... otros servicios)
```

### Paso 2: Crear el Administrador Inicial

```bash
# Crear usuario administrador
docker compose exec `
  -e ADMIN_EMAIL=admin@nexora.local `
  -e ADMIN_PASSWORD=NexoraLocal_2026_Segura `
  -e ADMIN_NAME="Administrador NEXORA" `
  identity-service python scripts/create_admin.py
```

**Resultado esperado:**
```
Administrador creado correctamente
```

### Paso 3: Verificar que la BD se creó correctamente

```bash
# Acceder a PostgreSQL
docker compose exec postgres psql -U nexora -d nexora_db

# Verificar esquemas
SELECT schema_name
FROM information_schema.schemata
WHERE schema_name IN ('identity', 'tenant', 'residential', 'parking', 'access')
ORDER BY schema_name;

# Verificar tabla de usuarios
SELECT * FROM identity.users;

# Salir
\q
```

**Resultado esperado:**
```
 schema_name
─────────────
 access
 identity
 parking
 residential
 tenant
(5 rows)
```

---

## 🧪 Pruebas de API

### Opción 1: Usando Swagger (Recomendado)

1. Abre: **http://localhost:8080/api/v1/identity/docs**
2. Busca `POST /auth/login`
3. Haz clic en "Try it out"
4. Ingresa:
   ```json
   {
     "email": "admin@nexora.local",
     "password": "NexoraLocal_2026_Segura"
   }
   ```
5. Haz clic en "Execute"

**Respuesta esperada:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "uuid-del-usuario",
    "email": "admin@nexora.local",
    "full_name": "Administrador NEXORA",
    "is_active": true,
    "created_at": "2026-11-30T21:50:00.000000+00:00"
  }
}
```

### Opción 2: Usando cURL

```bash
# 1. Login
curl -X POST http://localhost:8080/api/v1/identity/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@nexora.local",
    "password": "NexoraLocal_2026_Segura"
  }'

# Copiar el access_token de la respuesta

# 2. Obtener perfil del usuario actual
curl -X GET http://localhost:8080/api/v1/identity/auth/me \
  -H "Authorization: Bearer <COPIAR_TOKEN_AQUI>"
```

### Opción 3: Usando PowerShell

```powershell
# 1. Login
$response = Invoke-RestMethod `
  -Method Post `
  -Uri "http://localhost:8080/api/v1/identity/auth/login" `
  -Headers @{"Content-Type" = "application/json"} `
  -Body @{
    email = "admin@nexora.local"
    password = "NexoraLocal_2026_Segura"
  } | ConvertFrom-Json

$token = $response.access_token

# 2. Obtener perfil del usuario
Invoke-RestMethod `
  -Method Get `
  -Uri "http://localhost:8080/api/v1/identity/auth/me" `
  -Headers @{"Authorization" = "Bearer $token"}
```

---

## 📊 Checklist de Validación

### Identity Service
- [ ] Identity Service inicia correctamente
- [ ] PostgreSQL crea la tabla `identity.users`
- [ ] Administrador inicial creado
- [ ] Swagger abre en `/api/v1/identity/docs`
- [ ] POST `/auth/login` devuelve JWT válido
- [ ] GET `/auth/me` devuelve usuario autenticado
- [ ] Token vencido es rechazado (401)
- [ ] Credenciales incorrectas son rechazadas (401)
- [ ] Usuario desactivado es rechazado (403)

### Integración
- [ ] Nginx enruta correctamente `/api/v1/identity/*` al servicio
- [ ] Los 5 esquemas de BD existen en PostgreSQL

---

## 🔗 URLs de Acceso

| Componente | URL |
|-----------|-----|
| **Swagger Identity** | http://localhost:8080/api/v1/identity/docs |
| **API Gateway Health** | http://localhost:8080/health |
| **PostgreSQL** | localhost:5432 (usuario: nexora) |

---

## 📋 Logs y Diagnóstico

```bash
# Ver logs en tiempo real
docker compose logs -f identity-service

# Ver logs de PostgreSQL
docker compose logs -f postgres

# Ver logs de Nginx
docker compose logs -f nginx

# Listar todos los contenedores
docker compose ps

# Acceder a terminal del contenedor
docker compose exec identity-service /bin/bash

# Ver estadísticas
docker stats
```

---

## 🔄 Reconstruir y Reiniciar

```bash
# Reconstruir solo Identity Service
docker compose up -d --build identity-service nginx

# Reiniciar todos los servicios
docker compose restart

# Limpiar y comenzar de cero (BORRA DATOS)
docker compose down -v
docker compose up -d --build
```

---

## 📝 Notas Importantes

1. **JWT_SECRET_KEY**: Se generó aleatoriamente y está guardado en `.env`. Nunca lo hagas público.
2. **ADMIN_PASSWORD**: Cambiarla después de las primeras pruebas.
3. **Tokens**: Expiran en 15 minutos. En producción usaremos refresh tokens.
4. **Email**: Se valida con `EmailStr` de Pydantic. Debe ser un email válido.
5. **Contraseñas**: Mínimo 12 caracteres (validación en script de admin).

---

## 🎯 Próximos Pasos (Sprint 3)

- [ ] Implementar Tenant Service (organizaciones y conjuntos)
- [ ] Crear tablas de relaciones usuario-tenant
- [ ] Implementar roles y permisos
- [ ] Crear interfaz de login en Angular
- [ ] Implementar almacenamiento seguro de tokens
- [ ] Agregar refresh token rotatorio

---

**Versión:** 1.0.0 (Sprint 2)
**Última actualización:** Noviembre 30, 2026
