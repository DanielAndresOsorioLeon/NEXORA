"""
Excepciones personalizadas - Billing Service
FASE 5 - Backend Python/FastAPI
"""

from fastapi import HTTPException, status

class BillingServiceException(HTTPException):
    """Excepción base del Billing Service"""
    def __init__(
        self,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        detail: str = "An error occurred"
    ):
        super().__init__(status_code=status_code, detail=detail)

class ResourceNotFound(BillingServiceException):
    """Recurso no encontrado"""
    def __init__(self, resource: str = "Resource"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found"
        )

class UnauthorizedAccess(BillingServiceException):
    """Acceso no autorizado"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this resource"
        )

class InvalidOperation(BillingServiceException):
    """Operación inválida"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )

class DuplicateRecord(BillingServiceException):
    """Registro duplicado"""
    def __init__(self, detail: str = "Record already exists"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )

class InvalidAmount(BillingServiceException):
    """Monto inválido"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be greater than zero"
        )

class PaymentAlreadyProcessed(BillingServiceException):
    """Pago ya procesado"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail="Payment has already been processed"
        )

class InvalidStatus(BillingServiceException):
    """Status inválido"""
    def __init__(self, detail: str = "Invalid status"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )

class MultiTenantViolation(BillingServiceException):
    """Violación de aislamiento multi-tenant"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Multi-tenant isolation violation"
        )

class ExternalServiceError(BillingServiceException):
    """Error en servicio externo"""
    def __init__(self, service: str = "External service"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{service} is currently unavailable"
        )
