"""
Sistema de caché con Redis para optimizar queries frecuentes
"""
import json
import logging
from typing import Any, Optional, Callable
from functools import wraps
from datetime import timedelta
from uuid import UUID

import redis
from fastapi import Depends
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class CacheManager:
    """
    Gestor de caché con Redis
    
    Proporciona métodos para:
    - Guardar y recuperar datos en caché
    - Invalidar caché por patrón
    - Control automático de TTL (time-to-live)
    """
    
    DEFAULT_TTL = timedelta(hours=1)
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """
        Inicializar el gestor de caché
        
        Args:
            redis_url: URL de conexión a Redis (ej: "redis://localhost:6379")
        """
        try:
            # Parse la URL y conecta
            self.redis = redis.from_url(redis_url, decode_responses=True)
            # Verificar conexión
            self.redis.ping()
            self.available = True
            logger.info(f"✅ Redis caché conectado: {redis_url}")
        except Exception as e:
            self.available = False
            logger.warning(f"⚠️ Redis no disponible: {e}. Continuando sin caché.")
            self.redis = None
    
    def get(self, key: str) -> Optional[Any]:
        """
        Obtener un valor del caché
        
        Args:
            key: Clave del caché
        
        Retorna:
            Valor deserializado o None si no existe
        """
        if not self.available:
            return None
        
        try:
            value = self.redis.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            logger.error(f"❌ Error leyendo caché {key}: {e}")
            return None
    
    def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[timedelta] = None
    ) -> bool:
        """
        Guardar un valor en el caché
        
        Args:
            key: Clave del caché
            value: Valor a guardar (será serializado a JSON)
            ttl: Tiempo de expiración (default: 1 hora)
        
        Retorna:
            True si se guardó correctamente
        """
        if not self.available:
            return False
        
        try:
            ttl = ttl or self.DEFAULT_TTL
            seconds = int(ttl.total_seconds())
            
            self.redis.setex(
                key,
                seconds,
                json.dumps(value, default=str)
            )
            return True
        except Exception as e:
            logger.error(f"❌ Error escribiendo caché {key}: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Eliminar una clave del caché
        
        Args:
            key: Clave del caché
        
        Retorna:
            True si se eliminó correctamente
        """
        if not self.available:
            return False
        
        try:
            self.redis.delete(key)
            return True
        except Exception as e:
            logger.error(f"❌ Error eliminando caché {key}: {e}")
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """
        Eliminar todas las claves que coincidan con un patrón
        
        Uso:
            cache.delete_pattern("user:123:*")  # Elimina todas las claves del usuario
            cache.delete_pattern("org:456:*")   # Elimina todas las claves de la org
        
        Args:
            pattern: Patrón de claves a eliminar (ej: "org:*", "user:123:*")
        
        Retorna:
            Número de claves eliminadas
        """
        if not self.available:
            return 0
        
        try:
            keys = self.redis.keys(pattern)
            if keys:
                return self.redis.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"❌ Error eliminando patrón {pattern}: {e}")
            return 0
    
    def clear(self) -> bool:
        """
        Limpiar todo el caché
        
        ⚠️ USAR CON CUIDADO EN PRODUCCIÓN
        """
        if not self.available:
            return False
        
        try:
            self.redis.flushdb()
            logger.info("🗑️ Caché limpiado completamente")
            return True
        except Exception as e:
            logger.error(f"❌ Error limpiando caché: {e}")
            return False


# Instancia global del gestor de caché
_cache_manager: Optional[CacheManager] = None


def get_cache_manager(redis_url: str = "redis://localhost:6379") -> CacheManager:
    """
    Obtener la instancia global del gestor de caché
    
    Se inicializa en el startup de FastAPI si Redis está disponible
    """
    global _cache_manager
    
    if _cache_manager is None:
        _cache_manager = CacheManager(redis_url)
    
    return _cache_manager


def cache_key(*parts) -> str:
    """
    Construir una clave de caché con múltiples partes
    
    Uso:
        cache_key("user", user_id, "permissions", org_id)
        # Genera: "user:<user_id>:permissions:<org_id>"
    
    Args:
        parts: Partes de la clave (pueden ser UUID, str, int, etc)
    
    Retorna:
        Clave formateada (ej: "user:123e456:org:789a012")
    """
    return ":".join(str(p) for p in parts)


def cached(
    ttl: Optional[timedelta] = None,
    key_builder: Optional[Callable] = None
):
    """
    Decorador para cachear resultados de funciones
    
    Uso:
        @cached(ttl=timedelta(hours=1))
        def get_organization(org_id: UUID):
            # Esta función se cacheará por 1 hora
            return db.query(Organization).get(org_id)
        
        @cached(key_builder=lambda org_id: f"org:{org_id}")
        def get_organization(org_id: UUID):
            # Usar key_builder personalizado
            return db.query(Organization).get(org_id)
    
    Args:
        ttl: Tiempo de expiración del caché (default: 1 hora)
        key_builder: Función para construir la clave de caché personalizada
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache = get_cache_manager()
            
            # Construir clave de caché
            if key_builder:
                cache_key_str = key_builder(*args, **kwargs)
            else:
                # Por defecto: nombre_función:args:kwargs
                args_str = ":".join(str(a) for a in args)
                kwargs_str = ":".join(
                    f"{k}={v}" for k, v in sorted(kwargs.items())
                )
                cache_key_str = f"{func.__name__}:{args_str}:{kwargs_str}"
            
            # Intentar obtener del caché
            result = cache.get(cache_key_str)
            if result is not None:
                logger.debug(f"✅ Cache hit: {cache_key_str}")
                return result
            
            # Ejecutar función
            result = func(*args, **kwargs)
            
            # Guardar en caché
            cache.set(cache_key_str, result, ttl)
            logger.debug(f"💾 Cache miss, guardado: {cache_key_str}")
            
            return result
        
        return wrapper
    
    return decorator


class CacheInvalidator:
    """
    Ayudante para invalidar caché cuando cambian datos
    
    Uso:
        invalidator = CacheInvalidator(cache)
        
        # Cuando se actualiza una organización
        def update_organization(org_id):
            # ... código de actualización ...
            invalidator.invalidate_organization(org_id)
        
        # Cuando se agrega un usuario a una org
        def add_user_to_org(user_id, org_id):
            # ... código ...
            invalidator.invalidate_user_permissions(user_id, org_id)
            invalidator.invalidate_organization_members(org_id)
    """
    
    def __init__(self, cache: CacheManager):
        self.cache = cache
    
    def invalidate_organization(self, org_id: UUID):
        """Invalidar toda la caché de una organización"""
        self.cache.delete_pattern(f"org:{org_id}:*")
        logger.info(f"🗑️ Invalidado caché de organización {org_id}")
    
    def invalidate_condominium(self, condo_id: UUID, org_id: UUID):
        """Invalidar toda la caché de un conjunto"""
        self.cache.delete_pattern(f"condo:{condo_id}:*")
        # También invalidar la caché de su organización
        self.invalidate_organization(org_id)
        logger.info(f"🗑️ Invalidado caché de conjunto {condo_id}")
    
    def invalidate_user_permissions(self, user_id: UUID, org_id: UUID):
        """Invalidar permisos en caché del usuario"""
        self.cache.delete(f"user:{user_id}:permissions:{org_id}")
        logger.info(f"🗑️ Invalidados permisos del usuario {user_id} en org {org_id}")
    
    def invalidate_organization_members(self, org_id: UUID):
        """Invalidar lista de miembros de una organización"""
        self.cache.delete_pattern(f"org:{org_id}:members:*")
        logger.info(f"🗑️ Invalidada lista de miembros de org {org_id}")
