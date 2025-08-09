from fastapi import HTTPException, status
from typing import Any, Dict, Optional

class BillingSoftwareException(Exception):
    """Base exception for billing software application"""
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)

class NotFoundException(BillingSoftwareException):
    """Raised when a resource is not found"""
    def __init__(self, model_name: str, identifier: Any, identifier_name: str = "id"):
        super().__init__(
            message=f"{model_name} with {identifier_name} {identifier} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            details={identifier_name: identifier, "model": model_name}
        )

class AlreadyExistsException(BillingSoftwareException):
    """Raised when trying to create a resource that already exists"""
    def __init__(self, model_name: str, field_name: str, field_value: Any):
        super().__init__(
            message=f"{model_name} with {field_name} {field_value} already exists",
            status_code=status.HTTP_409_CONFLICT,
            details={field_name: field_value, "model": model_name}
        )

class DatabaseException(BillingSoftwareException):
    """Raised when database operations fail"""
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__(
            message=f"Database error: {message}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details={"original_error": str(original_error) if original_error else None}
        )

class ValidationException(BillingSoftwareException):
    """Raised when data validation fails"""
    def __init__(self, message: str, field_errors: Optional[Dict[str, str]] = None):
        super().__init__(
            message=f"Validation error: {message}",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details={"field_errors": field_errors or {}}
        )

class UnauthorizedException(BillingSoftwareException):
    """Raised when user is not authorized to perform an action"""
    def __init__(self, message: str = "Unauthorized access"):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED
        )

class ForbiddenException(BillingSoftwareException):
    """Raised when user is forbidden to perform an action"""
    def __init__(self, message: str = "Access forbidden"):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN
        )

class BadRequestException(BillingSoftwareException):
    """Raised when the request is malformed or invalid"""
    def __init__(self, message: str, field_errors: Optional[Dict[str, str]] = None):
        super().__init__(
            message=f"Bad request: {message}",
            status_code=status.HTTP_400_BAD_REQUEST,
            details={"field_errors": field_errors or {}}
        )

def handle_billing_exception(exc: BillingSoftwareException) -> HTTPException:
    """Convert custom exceptions to FastAPI HTTPException"""
    return HTTPException(
        status_code=exc.status_code,
        detail={
            "error": exc.message,
            "details": exc.details
        }
    ) 