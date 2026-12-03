# 🏦 FASE 5: BILLING SERVICE - Plan de Implementación

## 📋 Descripción General

Crear un **microservicio independiente (Billing Service)** para gestionar:
1. **Gastos (Expenses)** - Registros de gastos de administración
2. **Pagos de Administración (Payments)** - Recaudación de cuotas
3. **Facturación (Invoices)** - Facturas a residentes
4. **Proveedores (Vendors)** - Gestión de proveedores
5. **Reportes Financieros** - Reportes y análisis

---

## 🏗️ Arquitectura

### Estructura de Directorios
```
backend/billing-service/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuración
│   │   ├── security.py            # Seguridad JWT
│   │   ├── database.py            # Conexión a DB
│   │   ├── dependencies.py        # Dependencias
│   │   └── exceptions.py          # Excepciones
│   ├── models/
│   │   ├── __init__.py
│   │   ├── expense.py             # Modelo Gastos
│   │   ├── payment.py             # Modelo Pagos
│   │   ├── invoice.py             # Modelo Facturas
│   │   ├── vendor.py              # Modelo Proveedores
│   │   └── audit.py               # Auditoría
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── expense.py             # Schemas validación
│   │   ├── payment.py
│   │   ├── invoice.py
│   │   └── vendor.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── expenses.py        # CRUD Gastos
│   │       ├── payments.py        # CRUD Pagos
│   │       ├── invoices.py        # CRUD Facturas
│   │       ├── vendors.py         # CRUD Proveedores
│   │       ├── reports.py         # Reportes
│   │       └── health.py          # Health check
│   ├── services/
│   │   ├── __init__.py
│   │   ├── expense_service.py     # Lógica Gastos
│   │   ├── payment_service.py     # Lógica Pagos
│   │   ├── invoice_service.py     # Lógica Facturas
│   │   ├── vendor_service.py      # Lógica Proveedores
│   │   └── report_service.py      # Lógica Reportes
│   ├── utils/
│   │   ├── __init__.py
│   │   └── validators.py          # Validadores
│   └── middleware/
│       ├── __init__.py
│       └── audit.py               # Auditoría
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 001_create_billing_schema.py
│       ├── 002_create_expenses_table.py
│       ├── 003_create_payments_table.py
│       ├── 004_create_invoices_table.py
│       └── 005_create_vendors_table.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_expenses.py
│   ├── test_payments.py
│   ├── test_invoices.py
│   ├── test_vendors.py
│   └── test_reports.py
├── scripts/
│   ├── seed_initial_data.py
│   └── generate_reports.py
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🗄️ Diseño de Base de Datos

### Schema: `billing`

#### Tabla: `expenses` (Gastos)
```sql
CREATE TABLE billing.expenses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES tenant.organizations(id),
  condominium_id UUID NOT NULL REFERENCES tenant.condominiums(id),
  vendor_id UUID REFERENCES billing.vendors(id),
  
  category VARCHAR(50) NOT NULL,  -- utilities, maintenance, security, etc.
  description VARCHAR(255) NOT NULL,
  amount DECIMAL(10, 2) NOT NULL,
  currency VARCHAR(3) DEFAULT 'COP',
  
  expense_date DATE NOT NULL,
  due_date DATE,
  paid_date DATE,
  
  status VARCHAR(20) DEFAULT 'PENDING',  -- PENDING, APPROVED, PAID, REJECTED
  payment_method VARCHAR(50),
  
  attachment_url VARCHAR(500),
  notes TEXT,
  
  created_by UUID NOT NULL REFERENCES identity.users(id),
  approved_by UUID REFERENCES identity.users(id),
  
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now(),
  deleted_at TIMESTAMP,
  version INTEGER DEFAULT 1,
  
  INDEX idx_organization_condominium (organization_id, condominium_id),
  INDEX idx_expense_date (expense_date),
  INDEX idx_status (status)
);
```

#### Tabla: `payments` (Pagos de Administración)
```sql
CREATE TABLE billing.payments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES tenant.organizations(id),
  condominium_id UUID NOT NULL REFERENCES tenant.condominiums(id),
  membership_id UUID NOT NULL REFERENCES tenant.memberships(id),
  
  invoice_id UUID REFERENCES billing.invoices(id),
  
  period_month VARCHAR(7) NOT NULL,  -- YYYY-MM
  
  base_amount DECIMAL(10, 2) NOT NULL,
  additional_charges DECIMAL(10, 2) DEFAULT 0,
  discounts DECIMAL(10, 2) DEFAULT 0,
  total_amount DECIMAL(10, 2) NOT NULL,
  
  currency VARCHAR(3) DEFAULT 'COP',
  
  payment_date DATE NOT NULL,
  due_date DATE NOT NULL,
  actual_payment_date DATE,
  
  status VARCHAR(20) DEFAULT 'PENDING',  -- PENDING, PAID, PARTIAL, OVERDUE, CANCELLED
  payment_method VARCHAR(50),
  reference_number VARCHAR(100),
  
  late_fees DECIMAL(10, 2) DEFAULT 0,
  
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now(),
  deleted_at TIMESTAMP,
  version INTEGER DEFAULT 1,
  
  INDEX idx_organization_period (organization_id, period_month),
  INDEX idx_membership_period (membership_id, period_month),
  INDEX idx_status (status)
);
```

#### Tabla: `invoices` (Facturas)
```sql
CREATE TABLE billing.invoices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES tenant.organizations(id),
  condominium_id UUID NOT NULL REFERENCES tenant.condominiums(id),
  membership_id UUID NOT NULL REFERENCES tenant.memberships(id),
  
  invoice_number VARCHAR(50) NOT NULL UNIQUE,  -- INV-2024-001
  
  issue_date DATE NOT NULL,
  due_date DATE NOT NULL,
  paid_date DATE,
  
  concept VARCHAR(100) NOT NULL,  -- Administración, Servicios Especiales, etc.
  description TEXT,
  
  subtotal DECIMAL(10, 2) NOT NULL,
  tax_amount DECIMAL(10, 2) DEFAULT 0,  -- IVA
  discount_amount DECIMAL(10, 2) DEFAULT 0,
  total_amount DECIMAL(10, 2) NOT NULL,
  
  currency VARCHAR(3) DEFAULT 'COP',
  
  status VARCHAR(20) DEFAULT 'ISSUED',  -- ISSUED, SENT, PAID, OVERDUE, CANCELLED
  
  payment_reference VARCHAR(100),
  notes TEXT,
  
  document_url VARCHAR(500),  -- PDF generado
  
  created_by UUID NOT NULL REFERENCES identity.users(id),
  
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now(),
  deleted_at TIMESTAMP,
  version INTEGER DEFAULT 1,
  
  INDEX idx_organization_number (organization_id, invoice_number),
  INDEX idx_membership (membership_id),
  INDEX idx_status (status),
  INDEX idx_due_date (due_date)
);
```

#### Tabla: `vendors` (Proveedores)
```sql
CREATE TABLE billing.vendors (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES tenant.organizations(id),
  
  name VARCHAR(255) NOT NULL,
  business_id VARCHAR(50),  -- NIT, RUC, etc.
  email VARCHAR(255),
  phone VARCHAR(20),
  
  address VARCHAR(500),
  city VARCHAR(100),
  state VARCHAR(100),
  postal_code VARCHAR(20),
  
  contact_person VARCHAR(255),
  contact_email VARCHAR(255),
  contact_phone VARCHAR(20),
  
  payment_terms VARCHAR(100),  -- NET30, NET60, etc.
  
  is_active BOOLEAN DEFAULT true,
  
  bank_account_number VARCHAR(50),
  bank_name VARCHAR(255),
  
  notes TEXT,
  
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now(),
  deleted_at TIMESTAMP,
  version INTEGER DEFAULT 1,
  
  INDEX idx_organization_vendor (organization_id, is_active)
);
```

#### Tabla: `audit_logs` (Auditoría Financiera)
```sql
CREATE TABLE billing.audit_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES tenant.organizations(id),
  
  entity_type VARCHAR(50),  -- EXPENSE, PAYMENT, INVOICE, VENDOR
  entity_id UUID,
  
  action VARCHAR(50),  -- CREATE, UPDATE, DELETE, APPROVE, REJECT
  
  old_values JSONB,
  new_values JSONB,
  
  user_id UUID NOT NULL REFERENCES identity.users(id),
  ip_address VARCHAR(50),
  
  created_at TIMESTAMP DEFAULT now(),
  
  INDEX idx_organization_entity (organization_id, entity_type),
  INDEX idx_created_at (created_at)
);
```

---

## 📊 Modelos ORM (SQLAlchemy)

### Expense Model
```python
from sqlalchemy import Column, String, Numeric, Date, DateTime, UUID
from app.core.database import Base

class Expense(Base):
    __tablename__ = "expenses"
    __table_args__ = {"schema": "billing"}
    
    id = Column(UUID, primary_key=True)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"))
    condominium_id = Column(UUID, ForeignKey("tenant.condominiums.id"))
    vendor_id = Column(UUID, ForeignKey("billing.vendors.id"), nullable=True)
    
    category = Column(String(50), nullable=False)
    description = Column(String(255), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="COP")
    
    expense_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=True)
    paid_date = Column(Date, nullable=True)
    
    status = Column(String(20), default="PENDING")
    payment_method = Column(String(50), nullable=True)
    
    attachment_url = Column(String(500), nullable=True)
    notes = Column(String, nullable=True)
    
    created_by = Column(UUID, ForeignKey("identity.users.id"))
    approved_by = Column(UUID, ForeignKey("identity.users.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    version = Column(Integer, default=1)
```

### Payment Model
```python
class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = {"schema": "billing"}
    
    id = Column(UUID, primary_key=True)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"))
    condominium_id = Column(UUID, ForeignKey("tenant.condominiums.id"))
    membership_id = Column(UUID, ForeignKey("tenant.memberships.id"))
    invoice_id = Column(UUID, ForeignKey("billing.invoices.id"), nullable=True)
    
    period_month = Column(String(7), nullable=False)  # YYYY-MM
    
    base_amount = Column(Numeric(10, 2), nullable=False)
    additional_charges = Column(Numeric(10, 2), default=0)
    discounts = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(10, 2), nullable=False)
    
    currency = Column(String(3), default="COP")
    
    payment_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    actual_payment_date = Column(Date, nullable=True)
    
    status = Column(String(20), default="PENDING")
    payment_method = Column(String(50), nullable=True)
    reference_number = Column(String(100), nullable=True)
    
    late_fees = Column(Numeric(10, 2), default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    version = Column(Integer, default=1)
```

---

## 🔌 Endpoints API

### Expenses
```
POST   /api/billing/expenses              Crear gasto
GET    /api/billing/expenses              Listar gastos (con filtros)
GET    /api/billing/expenses/{id}         Obtener gasto
PATCH  /api/billing/expenses/{id}         Actualizar gasto
DELETE /api/billing/expenses/{id}         Eliminar gasto (soft delete)
POST   /api/billing/expenses/{id}/approve Aprobar gasto
POST   /api/billing/expenses/{id}/reject  Rechazar gasto
GET    /api/billing/expenses/summary      Resumen de gastos
```

### Payments
```
POST   /api/billing/payments              Crear pago
GET    /api/billing/payments              Listar pagos (con filtros)
GET    /api/billing/payments/{id}         Obtener pago
PATCH  /api/billing/payments/{id}         Actualizar pago
DELETE /api/billing/payments/{id}         Eliminar pago
POST   /api/billing/payments/{id}/mark-paid  Marcar como pagado
POST   /api/billing/payments/batch        Crear pagos en lote
GET    /api/billing/payments/pending      Pagos pendientes por período
```

### Invoices
```
POST   /api/billing/invoices              Crear factura
GET    /api/billing/invoices              Listar facturas
GET    /api/billing/invoices/{id}         Obtener factura
PATCH  /api/billing/invoices/{id}         Actualizar factura
DELETE /api/billing/invoices/{id}         Eliminar factura
GET    /api/billing/invoices/{id}/pdf     Descargar PDF
POST   /api/billing/invoices/{id}/send    Enviar por email
GET    /api/billing/invoices/summary      Resumen de facturas
```

### Vendors
```
POST   /api/billing/vendors               Crear proveedor
GET    /api/billing/vendors               Listar proveedores
GET    /api/billing/vendors/{id}          Obtener proveedor
PATCH  /api/billing/vendors/{id}          Actualizar proveedor
DELETE /api/billing/vendors/{id}          Eliminar proveedor (soft delete)
```

### Reports
```
GET    /api/billing/reports/expenses-summary    Resumen de gastos (mes/año)
GET    /api/billing/reports/payments-summary    Resumen de pagos recaudados
GET    /api/billing/reports/cash-flow          Flujo de caja
GET    /api/billing/reports/outstanding        Pagos pendientes
GET    /api/billing/reports/invoices-aging     Envejecimiento de facturas
GET    /api/billing/reports/export             Exportar (CSV/Excel)
```

---

## 🧪 Tests Planeados

### Unit Tests
- `test_expense_service.py` - 15 tests
- `test_payment_service.py` - 15 tests
- `test_invoice_service.py` - 15 tests
- `test_vendor_service.py` - 10 tests
- `test_report_service.py` - 10 tests

### Integration Tests
- `test_expenses_api.py` - 20 tests
- `test_payments_api.py` - 20 tests
- `test_invoices_api.py` - 20 tests
- `test_vendors_api.py` - 10 tests
- `test_reports_api.py` - 10 tests

**Total Tests:** 165 tests planeados

---

## 🔐 Seguridad y Autorización

### RBAC Requerido
- **SUPER_ADMIN**: Acceso total
- **ADMIN**: Administrador de organización (crear/editar/aprobar)
- **ACCOUNTANT**: Contador (consulta y reporte)
- **MEMBER**: Residente (solo sus propias facturas)

### Validaciones
- Solo SUPER_ADMIN y ADMIN pueden crear gastos/facturas
- Soft delete (marca como eliminado, no borra)
- Auditoría de todos los cambios
- Control multi-tenant estricto

---

## 📦 Dependencias

```
fastapi==0.104.1
sqlalchemy==2.0.23
alembic==1.13.1
pydantic==2.5.0
python-jose[cryptography]==3.3.0
psycopg2-binary==2.9.9
redis==5.0.1
aioredis==2.0.1
python-dotenv==1.0.0
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
python-multipart==0.0.6
reportlab==4.0.7  # PDF generation
openpyxl==3.1.2   # Excel reports
```

---

## ✅ Checklist de Implementación

### Fase 5.1: Estructura Base (3-5 horas)
- [ ] Crear estructura de directorios
- [ ] Setup Dockerfile y docker-compose
- [ ] Configurar FastAPI + SQLAlchemy
- [ ] Configurar Alembic para migraciones
- [ ] Setup variables de entorno

### Fase 5.2: Models + Database (5-8 horas)
- [ ] Crear modelos ORM (Expense, Payment, Invoice, Vendor)
- [ ] Crear schema `billing` en PostgreSQL
- [ ] Crear migraciones Alembic
- [ ] Validar con `docker compose up`

### Fase 5.3: Schemas + Validación (3-5 horas)
- [ ] Crear Pydantic schemas (request/response)
- [ ] Implementar validadores
- [ ] Error handling

### Fase 5.4: Services (10-15 horas)
- [ ] Implementar ExpenseService
- [ ] Implementar PaymentService
- [ ] Implementar InvoiceService
- [ ] Implementar VendorService
- [ ] Implementar ReportService

### Fase 5.5: API Routes (10-15 horas)
- [ ] Implementar endpoints de Expenses
- [ ] Implementar endpoints de Payments
- [ ] Implementar endpoints de Invoices
- [ ] Implementar endpoints de Vendors
- [ ] Implementar endpoints de Reports

### Fase 5.6: Testing (8-12 horas)
- [ ] Tests unitarios (todos los servicios)
- [ ] Tests de integración (todos los endpoints)
- [ ] Medir cobertura
- [ ] Validar con Docker

### Fase 5.7: Frontend (12-18 horas)
- [ ] Componentes CRUD (Expenses, Payments, Invoices, Vendors)
- [ ] Dashboard financiero
- [ ] Reportes visuales
- [ ] Exportación de datos

---

## 📅 Timeline Estimado

**Total:** 50-70 horas
**Inicio:** Después de completar FASE 4
**Fecha Estimada:** 2 semanas (8-10 días de trabajo)

---

## 🎯 Dependencias Externas

✅ **Tenant Service** - Para obtener organizaciones y conjuntos
✅ **Identity Service** - Para autenticación y usuarios
⏳ **Notification Service** (Fase 8) - Para notificaciones de pagos
⏳ **Email Service** (Fase 8) - Para enviar facturas por email

---

**Próximos Pasos:**
1. Esperar a que FASE 4 (Frontend) se complete
2. Iniciar FASE 5.1 (Estructura base)
3. Seguir con la secuencia hasta tener Billing Service funcional

*Documento de planificación: 2026-12-03*
