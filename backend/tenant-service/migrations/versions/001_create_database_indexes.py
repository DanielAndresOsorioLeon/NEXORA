"""
Crear índices de base de datos para optimización

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Crear todos los índices necesarios para Tenant Service
    
    Estrategia de índices:
    1. Foreign Keys: Acceso rápido a registros relacionados
    2. Slugs únicos: Búsqueda por nombre/slug
    3. Status: Filtrar registros activos
    4. Fechas: Ordenamiento por created_at/updated_at
    5. Búsquedas: Códigos únicos (roles, permisos)
    
    Impacto esperado:
    - Búsquedas por ID/FK: 0.1-0.5 ms
    - Listar miembros: 1-5 ms
    - Filtros complejos: 2-10 ms
    """
    
    # ============================================================
    # ORGANIZACIONES
    # ============================================================
    op.create_index(
        'idx_organizations_slug',
        'organizations',
        ['slug'],
        schema='tenant',
        unique=False
    )
    op.create_index(
        'idx_organizations_type',
        'organizations',
        ['organization_type'],
        schema='tenant'
    )
    op.create_index(
        'idx_organizations_active',
        'organizations',
        ['is_active'],
        schema='tenant'
    )
    op.create_index(
        'idx_organizations_created',
        'organizations',
        ['created_at'],
        schema='tenant'
    )
    
    # ============================================================
    # CONJUNTOS/CONDOMINIOS
    # ============================================================
    op.create_index(
        'idx_condominiums_org',
        'condominiums',
        ['organization_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_condominiums_org_slug',
        'condominiums',
        ['organization_id', 'slug'],
        schema='tenant',
        unique=True
    )
    op.create_index(
        'idx_condominiums_active',
        'condominiums',
        ['is_active'],
        schema='tenant'
    )
    op.create_index(
        'idx_condominiums_created',
        'condominiums',
        ['created_at'],
        schema='tenant'
    )
    
    # ============================================================
    # USUARIOS EN ORGANIZACIONES
    # ============================================================
    op.create_index(
        'idx_users_orgs_user',
        'users_organizations',
        ['user_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_users_orgs_org',
        'users_organizations',
        ['organization_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_users_orgs_user_org',
        'users_organizations',
        ['user_id', 'organization_id'],
        schema='tenant',
        unique=True
    )
    op.create_index(
        'idx_users_orgs_status',
        'users_organizations',
        ['status'],
        schema='tenant'
    )
    op.create_index(
        'idx_users_orgs_role',
        'users_organizations',
        ['role_id'],
        schema='tenant'
    )
    
    # ============================================================
    # USUARIOS EN CONJUNTOS
    # ============================================================
    op.create_index(
        'idx_users_condos_user',
        'users_condominiums',
        ['user_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_users_condos_condo',
        'users_condominiums',
        ['condominium_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_users_condos_user_condo',
        'users_condominiums',
        ['user_id', 'condominium_id'],
        schema='tenant',
        unique=True
    )
    op.create_index(
        'idx_users_condos_status',
        'users_condominiums',
        ['status'],
        schema='tenant'
    )
    op.create_index(
        'idx_users_condos_role',
        'users_condominiums',
        ['role_id'],
        schema='tenant'
    )
    
    # ============================================================
    # ROLES Y PERMISOS
    # ============================================================
    op.create_index(
        'idx_roles_code',
        'roles',
        ['code'],
        schema='tenant',
        unique=True
    )
    op.create_index(
        'idx_roles_active',
        'roles',
        ['is_active'],
        schema='tenant'
    )
    op.create_index(
        'idx_permissions_code',
        'permissions',
        ['code'],
        schema='tenant',
        unique=True
    )
    op.create_index(
        'idx_role_perms_role',
        'role_permissions',
        ['role_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_role_perms_perm',
        'role_permissions',
        ['permission_id'],
        schema='tenant'
    )
    op.create_index(
        'idx_role_perms_pair',
        'role_permissions',
        ['role_id', 'permission_id'],
        schema='tenant',
        unique=True
    )


def downgrade() -> None:
    """
    Eliminar todos los índices
    """
    
    # Organizaciones
    op.drop_index('idx_organizations_slug', schema='tenant')
    op.drop_index('idx_organizations_type', schema='tenant')
    op.drop_index('idx_organizations_active', schema='tenant')
    op.drop_index('idx_organizations_created', schema='tenant')
    
    # Conjuntos
    op.drop_index('idx_condominiums_org', schema='tenant')
    op.drop_index('idx_condominiums_org_slug', schema='tenant')
    op.drop_index('idx_condominiums_active', schema='tenant')
    op.drop_index('idx_condominiums_created', schema='tenant')
    
    # Usuarios en organizaciones
    op.drop_index('idx_users_orgs_user', schema='tenant')
    op.drop_index('idx_users_orgs_org', schema='tenant')
    op.drop_index('idx_users_orgs_user_org', schema='tenant')
    op.drop_index('idx_users_orgs_status', schema='tenant')
    op.drop_index('idx_users_orgs_role', schema='tenant')
    
    # Usuarios en conjuntos
    op.drop_index('idx_users_condos_user', schema='tenant')
    op.drop_index('idx_users_condos_condo', schema='tenant')
    op.drop_index('idx_users_condos_user_condo', schema='tenant')
    op.drop_index('idx_users_condos_status', schema='tenant')
    op.drop_index('idx_users_condos_role', schema='tenant')
    
    # Roles y permisos
    op.drop_index('idx_roles_code', schema='tenant')
    op.drop_index('idx_roles_active', schema='tenant')
    op.drop_index('idx_permissions_code', schema='tenant')
    op.drop_index('idx_role_perms_role', schema='tenant')
    op.drop_index('idx_role_perms_perm', schema='tenant')
    op.drop_index('idx_role_perms_pair', schema='tenant')
