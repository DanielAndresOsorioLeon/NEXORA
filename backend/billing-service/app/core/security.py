"""
Seguridad JWT y autenticación - Billing Service
FASE 5 - Backend Python/FastAPI
"""

from datetime import datetime, timedelta
from typing import Optional, Any
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
import logging

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)
security = HTTPBearer()

class TokenData:
    """Datos extraídos del JWT"""
    def __init__(self, sub: str, user_id: str, organization_id: str, roles: list):
        self.sub = sub
        self.user_id = user_id
        self.organization_id = organization_id
        self.roles = roles

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """Crear token JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt

def verify_token(token: str) -> TokenData:
    """Verificar y extraer datos del token JWT"""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        user_id: str = payload.get("sub")
        organization_id: str = payload.get("organization_id")
        roles: list = payload.get("roles", [])
        
        if user_id is None or organization_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return TokenData(
            sub=user_id,
            user_id=user_id,
            organization_id=organization_id,
            roles=roles
        )
    except JWTError as e:
        logger.error(f"JWT validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user(
    credentials: HTTPAuthCredentials = Depends(security)
) -> TokenData:
    """Dependencia para obtener usuario actual"""
    return verify_token(credentials.credentials)

def require_role(*allowed_roles: str):
    """Dependencia para requerir cierto rol"""
    async def role_checker(current_user: TokenData = Depends(get_current_user)) -> TokenData:
        if not any(role in current_user.roles for role in allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker

def require_organization(organization_id: str):
    """Dependencia para verificar organización"""
    async def org_checker(current_user: TokenData = Depends(get_current_user)) -> TokenData:
        if current_user.organization_id != organization_id and "SUPER_ADMIN" not in current_user.roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        return current_user
    return org_checker
