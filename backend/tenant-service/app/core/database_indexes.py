"""
Documentación e índices de base de datos para optimización

Este módulo documenta todos los índices que deben existir en la base de datos
para optimizar queries frecuentes en Tenant Service.

Índices a crear mediante migraciones Alembic:
"""

# Índices críticos por modelo
REQUIRED_INDEXES = {
    "tenant.organizations": [
        # (column_names, unique, description)
        (["slug"], False, "Búsqueda rápida por slug"),
        (["organization_type"], False, "Filtrar por tipo de organización"),
        (["is_active"], False, "Filtrar organizaciones activas"),
        (["created_at"], False, "Ordenar por fecha de creación"),
    ],
    
    "tenant.condominiums": [
        (["organization_id"], False, "Listar conjuntos por organización"),
        (["organization_id", "slug"], True, "Slug único por organización"),
        (["is_active"], False, "Filtrar conjuntos activos"),
        (["created_at"], False, "Ordenar por fecha"),
    ],
    
    "tenant.users_organizations": [
        (["user_id"], False, "Encontrar orgs del usuario"),
        (["organization_id"], False, "Encontrar miembros de org"),
        (["user_id", "organization_id"], True, "Una membresía por usuario-org"),
        (["status"], False, "Filtrar membresías activas"),
        (["role_id"], False, "Filtrar por rol"),
    ],
    
    "tenant.users_condominiums": [
        (["user_id"], False, "Encontrar condos del usuario"),
        (["condominium_id"], False, "Encontrar miembros de condo"),
        (["user_id", "condominium_id"], True, "Una membresía por usuario-condo"),
        (["status"], False, "Filtrar membresías activas"),
        (["role_id"], False, "Filtrar por rol"),
    ],
    
    "tenant.roles": [
        (["code"], True, "Búsqueda única por código"),
        (["is_active"], False, "Filtrar roles activos"),
    ],
    
    "tenant.permissions": [
        (["code"], True, "Búsqueda única por código"),
    ],
    
    "tenant.role_permissions": [
        (["role_id"], False, "Encontrar permisos del rol"),
        (["permission_id"], False, "Encontrar roles con este permiso"),
        (["role_id", "permission_id"], True, "Una asignación por rol-permiso"),
    ],
}


# Estrategia de índices
INDEX_STRATEGY = """
ÍNDICES PARA TENANT SERVICE
============================

1. ORGANIZACIONES (organizations)
   - slug: búsqueda por nombre único
   - organization_type: filtrar por tipo (COMPANY vs INDEPENDENT)
   - is_active: queries mostrar solo activas
   - created_at: ordenamiento por fecha

2. CONJUNTOS (condominiums)
   - (organization_id, slug): slug único dentro de org + lista rápida
   - organization_id: listar condos de una org
   - is_active: filtrar activos
   - created_at: ordenamiento

3. MEMBRESÍAS EN ORGANIZACIONES (users_organizations)
   - user_id: "¿A qué orgs pertenece este usuario?"
   - organization_id: "¿Quiénes son miembros de esta org?"
   - (user_id, organization_id): verificar existencia de membresía
   - status: filtrar solo ACTIVE
   - role_id: "¿Qué usuarios tienen este rol?"

4. MEMBRESÍAS EN CONJUNTOS (users_condominiums)
   - Misma estrategia que organizations
   - user_id: "¿A qué conjuntos pertenece?"
   - condominium_id: "¿Quiénes son miembros de este condo?"

5. ROLES Y PERMISOS
   - roles.code: búsqueda única
   - permissions.code: búsqueda única
   - (role_id, permission_id): verificar asignación

IMPACTO ESPERADO
================
✅ Búsquedas por ID/FK: 0.1-0.5 ms (índices de llave foránea)
✅ Búsquedas por slug: 0.2-1 ms (índices únicos)
✅ Listar miembros: 1-5 ms (índices de FK + status)
✅ Filtros complejos: 2-10 ms (índices compuestos)
⚠️ Full table scans: evitar (10-100 ms+)

PRÓXIMAS FASES
==============
- Fase 1.4: Crear migraciones con estos índices
- Fase 1.5: Soft delete + audit logs
- Fase 2: Testing y validación de índices con datos reales
"""


def get_migration_sql() -> str:
    """
    SQL para crear todos los índices (usar en migración Alembic)
    
    Uso en alembic/versions/xxx_add_indexes.py:
        from app.core.database_indexes import get_migration_sql
        
        def upgrade():
            sql = get_migration_sql()
            op.execute(sql)
    """
    
    sql_statements = []
    
    # Organizaciones
    sql_statements.extend([
        "CREATE INDEX idx_organizations_slug ON tenant.organizations(slug);",
        "CREATE INDEX idx_organizations_type ON tenant.organizations(organization_type);",
        "CREATE INDEX idx_organizations_active ON tenant.organizations(is_active);",
        "CREATE INDEX idx_organizations_created ON tenant.organizations(created_at);",
    ])
    
    # Conjuntos
    sql_statements.extend([
        "CREATE INDEX idx_condominiums_org ON tenant.condominiums(organization_id);",
        "CREATE UNIQUE INDEX idx_condominiums_org_slug ON tenant.condominiums(organization_id, slug);",
        "CREATE INDEX idx_condominiums_active ON tenant.condominiums(is_active);",
        "CREATE INDEX idx_condominiums_created ON tenant.condominiums(created_at);",
    ])
    
    # Usuarios en organizaciones
    sql_statements.extend([
        "CREATE INDEX idx_users_orgs_user ON tenant.users_organizations(user_id);",
        "CREATE INDEX idx_users_orgs_org ON tenant.users_organizations(organization_id);",
        "CREATE UNIQUE INDEX idx_users_orgs_user_org ON tenant.users_organizations(user_id, organization_id);",
        "CREATE INDEX idx_users_orgs_status ON tenant.users_organizations(status);",
        "CREATE INDEX idx_users_orgs_role ON tenant.users_organizations(role_id);",
    ])
    
    # Usuarios en conjuntos
    sql_statements.extend([
        "CREATE INDEX idx_users_condos_user ON tenant.users_condominiums(user_id);",
        "CREATE INDEX idx_users_condos_condo ON tenant.users_condominiums(condominium_id);",
        "CREATE UNIQUE INDEX idx_users_condos_user_condo ON tenant.users_condominiums(user_id, condominium_id);",
        "CREATE INDEX idx_users_condos_status ON tenant.users_condominiums(status);",
        "CREATE INDEX idx_users_condos_role ON tenant.users_condominiums(role_id);",
    ])
    
    # Roles y permisos
    sql_statements.extend([
        "CREATE UNIQUE INDEX idx_roles_code ON tenant.roles(code);",
        "CREATE INDEX idx_roles_active ON tenant.roles(is_active);",
        "CREATE UNIQUE INDEX idx_permissions_code ON tenant.permissions(code);",
        "CREATE INDEX idx_role_perms_role ON tenant.role_permissions(role_id);",
        "CREATE INDEX idx_role_perms_perm ON tenant.role_permissions(permission_id);",
        "CREATE UNIQUE INDEX idx_role_perms_pair ON tenant.role_permissions(role_id, permission_id);",
    ])
    
    return "\n".join(sql_statements)


if __name__ == "__main__":
    print("Índices necesarios para Tenant Service:")
    print(INDEX_STRATEGY)
    print("\n" + "="*50)
    print("SQL para crear índices:")
    print("="*50)
    print(get_migration_sql())
