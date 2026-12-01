"""
Script para sembrar roles y permisos iniciales
Uso: python -m scripts.seed_roles
"""
from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.role import Role
from app.models.permission import Permission, RolePermission


ROLES = [
    ("SUPER_ADMIN", "Administrador de plataforma", "PLATFORM"),
    ("COMPANY_ADMIN", "Administrador empresarial", "ORGANIZATION"),
    ("INDEPENDENT_ADMIN", "Administrador de copropiedad independiente", "ORGANIZATION"),
    ("CONDO_ADMIN", "Administrador de conjunto", "CONDOMINIUM"),
    ("SECURITY_GUARD", "Vigilante", "CONDOMINIUM"),
    ("RESIDENT", "Residente", "CONDOMINIUM"),
]

PERMISSIONS = [
    ("organization.create", "Crear organizaciones"),
    ("organization.read", "Consultar organizaciones"),
    ("condominium.create", "Crear conjuntos"),
    ("condominium.read", "Consultar conjuntos"),
    ("membership.create", "Crear membresías"),
    ("membership.read", "Consultar membresías"),
    ("parking.manage", "Administrar parqueaderos"),
    ("access.manage", "Administrar accesos"),
]


def seed():
    """Sembrar roles y permisos iniciales"""
    
    with SessionLocal() as db:
        
        roles = {}
        
        # Crear roles
        for code, name, scope in ROLES:
            
            role = db.scalar(
                select(Role).where(Role.code == code)
            )
            
            if role is None:
                role = Role(
                    code=code,
                    name=name,
                    scope=scope,
                    is_active=True
                )
                db.add(role)
                db.flush()
            
            roles[code] = role
        
        permissions = {}
        
        # Crear permisos
        for code, description in PERMISSIONS:
            
            permission = db.scalar(
                select(Permission).where(
                    Permission.code == code
                )
            )
            
            if permission is None:
                permission = Permission(
                    code=code,
                    description=description
                )
                db.add(permission)
                db.flush()
            
            permissions[code] = permission
        
        # Asignar permisos a roles
        grants = {
            "SUPER_ADMIN": list(permissions.keys()),
            "COMPANY_ADMIN": [
                "organization.read",
                "condominium.create",
                "condominium.read",
                "membership.read"
            ],
            "INDEPENDENT_ADMIN": [
                "organization.read",
                "condominium.create",
                "condominium.read",
                "membership.read",
                "parking.manage",
                "access.manage"
            ],
            "CONDO_ADMIN": [
                "condominium.read",
                "membership.read",
                "parking.manage",
                "access.manage"
            ],
            "SECURITY_GUARD": [
                "condominium.read",
                "access.manage"
            ],
            "RESIDENT": [
                "condominium.read"
            ]
        }
        
        for role_code, permission_codes in grants.items():
            
            role = roles[role_code]
            
            for permission_code in permission_codes:
                
                permission = permissions[permission_code]
                
                existing = db.scalar(
                    select(RolePermission).where(
                        RolePermission.role_id == role.id,
                        RolePermission.permission_id == permission.id
                    )
                )
                
                if existing is None:
                    db.add(
                        RolePermission(
                            role_id=role.id,
                            permission_id=permission.id
                        )
                    )
        
        db.commit()
        
        print("✅ NEXORA: roles y permisos iniciales creados.")


if __name__ == "__main__":
    seed()
