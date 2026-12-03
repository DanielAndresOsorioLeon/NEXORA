"""
Esquemas para paginación de resultados
"""
from typing import Generic, TypeVar, List
from pydantic import BaseModel, Field

T = TypeVar('T')


class PaginationParams(BaseModel):
    """
    Parámetros estándar de paginación para queries
    
    Uso en endpoints:
        @app.get("/items")
        def list_items(
            pagination: PaginationParams = Depends()
        ):
            items = db.query(Item).offset(pagination.skip).limit(pagination.limit).all()
            return PaginatedResponse(items=items, total=len(items), skip=pagination.skip, limit=pagination.limit)
    """
    skip: int = Field(default=0, ge=0, description="Número de registros a saltar")
    limit: int = Field(default=20, ge=1, le=100, description="Número máximo de registros a devolver")


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Respuesta paginada genérica
    
    Proporciona:
    - items: Lista de items de tipo T
    - total: Número total de registros (en esta página)
    - skip: Registros saltados (para saber dónde estamos)
    - limit: Límite de registros por página
    - has_more: Si hay más registros disponibles
    
    Uso:
        @app.get("/organizations", response_model=PaginatedResponse[OrganizationResponse])
        def list_organizations(
            pagination: PaginationParams = Depends()
        ):
            orgs = db.query(Organization).offset(pagination.skip).limit(pagination.limit).all()
            count = db.query(Organization).count()
            
            return PaginatedResponse(
                items=orgs,
                total=len(orgs),
                skip=pagination.skip,
                limit=pagination.limit,
                has_more=(pagination.skip + pagination.limit) < count
            )
    """
    items: List[T]
    total: int = Field(description="Número de items en esta página")
    skip: int = Field(description="Número de registros saltados")
    limit: int = Field(description="Límite de registros por página")
    has_more: bool = Field(description="Indica si hay más registros disponibles")


class CursorPaginationParams(BaseModel):
    """
    Paginación por cursor (mejor para datos en tiempo real)
    
    Usado cuando los datos cambian frecuentemente o para evitar problemas
    de offset con inserciones/eliminaciones concurrentes.
    
    Uso:
        @app.get("/events")
        def list_events(cursor: CursorPaginationParams = Depends()):
            # cursor.after es el último ID del que queremos registros posteriores
            events = db.query(Event).filter(Event.id > cursor.after).limit(cursor.limit).all()
            return PaginatedResponse(
                items=events,
                total=len(events),
                ...
            )
    """
    after: str | None = Field(default=None, description="ID del último registro visto (cursor)")
    limit: int = Field(default=20, ge=1, le=100, description="Número máximo de registros a devolver")
