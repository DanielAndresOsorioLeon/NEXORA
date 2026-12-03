"""
Funciones de seguridad y autenticación para Tenant Service
"""
from typing import Optional
from datetime import datetime, timezone
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db_session
from app.models.organization import Organization
from app.models.membership import UserOrganization, UserCondominium
from app.models.condominium import Condominium
from app.models.role import Role


# Esquema de seguridad
security = HTTPBearer()


class CurrentUser:
    """Modelo para el usuario actual extraído del JWT"""
    def __init__(
        self,
        user_id: UUID,
        email: str,
        iat: datetime,
        exp: datetime,
        iss: str
    ):
        self.user_id = user_id
        self.email = email
        self.iat = iat
        self.exp = exp
        self.iss = iss


def decode_token(token: str) -> dict:
    """
    Decodificar y validar JWT token
    
    Lanza:
        HTTPException: Si el token es inválido o expirado
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            issuer=settings.JWT_ISSUER
        )
        return payload
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token inválido: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )


async def get_current_user(
    credentials = Depends(security),
) -> CurrentUser:
    """
    Extraer y validar usuario del JWT token
    
    Uso:
        @app.get("/protected")
        def protected(user: CurrentUser = Depends(get_current_user)):
            return {"user": user.user_id}
    """
    # Extraer token del objeto credentials
    token = credentials.credentials if hasattr(credentials, 'credentials') else str(credentials)
    payload = decode_token(token)
    
    user_id = payload.get("sub")
    email = payload.get("email")
    iat = datetime.fromtimestamp(payload.get("iat"), tz=timezone.utc)
    exp = datetime.fromtimestamp(payload.get("exp"), tz=timezone.utc)
    iss = payload.get("iss")
    
    if not user_id or not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token contiene datos inválidos",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return CurrentUser(
        user_id=UUID(user_id),
        email=email,
        iat=iat,
        exp=exp,
        iss=iss
    )


def verify_organization_access(
    user: CurrentUser,
    organization: Organization,
    db: Session
) -> UserOrganization:
    """
    Verificar que el usuario tiene acceso a la organización
    
    Retorna:
        UserOrganization: La membresía del usuario en la organización
    
    Lanza:
        HTTPException 403: Si el usuario no tiene acceso
    """
    membership = db.scalar(
        select(UserOrganization).where(
            UserOrganization.user_id == user.user_id,
            UserOrganization.organization_id == organization.id,
            UserOrganization.status == "ACTIVE"
        )
    )
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes acceso a esta organización"
        )
    
    return membership


def verify_condominium_access(
    user: CurrentUser,
    condominium: Condominium,
    db: Session
) -> UserCondominium:
    """
    Verificar que el usuario tiene acceso al conjunto
    
    Retorna:
        UserCondominium: La membresía del usuario en el conjunto
    
    Lanza:
        HTTPException 403: Si el usuario no tiene acceso
    """
    # Primero verificar que tiene acceso a la organización
    org = db.scalar(
        select(Organization).where(Organization.id == condominium.organization_id)
    )
    verify_organization_access(user, org, db)
    
    # Luego verificar acceso al conjunto
    membership = db.scalar(
        select(UserCondominium).where(
            UserCondominium.user_id == user.user_id,
            UserCondominium.condominium_id == condominium.id,
            UserCondominium.status == "ACTIVE"
        )
    )
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes acceso a este conjunto"
        )
    
    return membership


def is_platform_admin(user: CurrentUser) -> bool:
    """
    Verificar si el usuario es administrador de plataforma
    
    Un usuario es admin de plataforma si:
    - Su email está en PLATFORM_ADMIN_EMAILS
    """
    admin_emails = settings.PLATFORM_ADMIN_EMAILS.split(",")
    return user.email.strip() in [email.strip() for email in admin_emails]


def require_platform_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    """
    Dependencia: requiere que el usuario sea administrador de plataforma
    
    Uso:
        @app.post("/admin-only")
        def admin_endpoint(user: CurrentUser = Depends(require_platform_admin)):
            return {"admin": user.email}
    """
    if not is_platform_admin(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores de plataforma pueden acceder"
        )
    return user
