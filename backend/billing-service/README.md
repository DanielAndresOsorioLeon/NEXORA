# NEXORA Billing Service

## Descripción
Microservicio para gestionar aspecto contable del sistema NEXORA (Gastos, Pagos, Facturas, Proveedores y Reportes).

## Status: 🟡 En Desarrollo (FASE 5)

### Módulos Implementados
- ✅ Configuración base (FastAPI, SQLAlchemy, JWT)
- ✅ Modelos ORM (Expense, Payment, Invoice, Vendor, AuditLog)
- ✅ Rutas API (stubs listos para implementar)
- ⏳ Servicios de lógica (FASE 5.4)
- ⏳ Schemas de validación (FASE 5.3)
- ⏳ Tests (FASE 5.6)

## Arquitectura

### Base de Datos
- **Postgres 17**
- **Schema: `billing`**
- **Tablas:** expenses, payments, invoices, vendors, audit_logs
- **Índices:** 15+ para optimización

### APIs REST
- `/api/v1/expenses` - CRUD de Gastos
- `/api/v1/payments` - CRUD de Pagos
- `/api/v1/invoices` - CRUD de Facturas
- `/api/v1/vendors` - CRUD de Proveedores
- `/api/v1/reports` - Reportes financieros
- `/health` - Health checks

## Instalación & Desarrollo

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env

# Ejecutar migraciones (cuando Alembic esté listo)
alembic upgrade head

# Iniciar servidor
python app/main.py
```

## Docker

```bash
# Build
docker build -t nexora-billing-service:1.0.0 .

# Run
docker run -p 8081:8081 --env-file .env nexora-billing-service:1.0.0
```

## Stack Técnico
- **FastAPI** - Framework web moderno
- **SQLAlchemy** - ORM
- **Pydantic** - Validación de datos
- **JWT** - Autenticación
- **PostgreSQL** - Base de datos
- **Redis** - Cache
- **Alembic** - Migraciones

## Próximas Fases
- Fase 5.3: Crear Pydantic Schemas
- Fase 5.4: Implementar Services
- Fase 5.5: Implementar API Routes
- Fase 5.6: Tests (Unit + Integration)
- Fase 5.7: Frontend Components

## Documentación
Ver: `FASE_5_BILLING_SERVICE_PLAN.md`

---
*NEXORA - Sistema ERP Multi-Tenant*
