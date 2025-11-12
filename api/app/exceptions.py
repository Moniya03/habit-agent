"""
Custom exceptions and exception handlers for the API.
"""

from typing import Any, Optional, List
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from beanie.exceptions import DocumentNotFound

from app.schemas.responses import ErrorResponse, ErrorDetail
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


# Custom Exceptions
class HabitAgentException(Exception):
    """Base exception for Habit Agent API."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[List[ErrorDetail]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or []
        super().__init__(self.message)


class ResourceNotFoundException(HabitAgentException):
    """Exception raised when a resource is not found."""

    def __init__(self, resource: str, resource_id: str):
        message = f"{resource} with ID '{resource_id}' not found"
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            details=[ErrorDetail(message=message, field=None, code="RESOURCE_NOT_FOUND")]
        )


class ValidationException(HabitAgentException):
    """Exception raised for validation errors."""

    def __init__(self, message: str, details: Optional[List[ErrorDetail]] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class DuplicateResourceException(HabitAgentException):
    """Exception raised when trying to create a duplicate resource."""

    def __init__(self, resource: str, field: str, value: str):
        message = f"{resource} with {field} '{value}' already exists"
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            details=[ErrorDetail(field=field, message=message, code="DUPLICATE_RESOURCE")]
        )


class DatabaseException(HabitAgentException):
    """Exception raised for database-related errors."""

    def __init__(self, message: str = "Database operation failed"):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=[ErrorDetail(message=message, field=None, code="DATABASE_ERROR")]
        )


class InvalidOperationException(HabitAgentException):
    """Exception raised when an operation is invalid."""

    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            details=[ErrorDetail(message=message, field=None, code="INVALID_OPERATION")]
        )


class UnauthorizedException(HabitAgentException):
    """Exception raised for authentication failures."""

    def __init__(self, message: str = "Unauthorized"):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            details=[ErrorDetail(message=message, field=None, code="UNAUTHORIZED")]
        )


class BadRequestException(HabitAgentException):
    """Exception raised for bad requests."""

    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            details=[ErrorDetail(message=message, field=None, code="BAD_REQUEST")]
        )


# Exception Handlers
async def habit_agent_exception_handler(
    request: Request,
    exc: HabitAgentException
) -> JSONResponse:
    """Handle custom HabitAgent exceptions."""
    logger.error(
        f"HabitAgentException: {exc.message}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "status_code": exc.status_code
        }
    )

    error_response = ErrorResponse(
        success=False,
        message=exc.message,
        errors=exc.details if exc.details else None
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump(exclude_none=True)
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """Handle FastAPI validation errors."""
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        errors.append(
            ErrorDetail(
                field=field,
                message=error["msg"],
                code="VALIDATION_ERROR"
            )
        )

    logger.warning(
        f"Validation error on {request.url.path}",
        extra={"errors": errors, "method": request.method}
    )

    error_response = ErrorResponse(
        success=False,
        message="Validation error",
        errors=errors
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.model_dump(exclude_none=True)
    )


async def document_not_found_exception_handler(
    request: Request,
    exc: DocumentNotFound
) -> JSONResponse:
    """Handle Beanie DocumentNotFound errors."""
    logger.warning(
        f"Document not found: {request.url.path}",
        extra={"method": request.method}
    )

    error_response = ErrorResponse(
        success=False,
        message="Resource not found",
        errors=[ErrorDetail(message="The requested resource was not found", field=None, code="NOT_FOUND")]
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response.model_dump(exclude_none=True)
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """Handle all other unhandled exceptions."""
    logger.error(
        f"Unhandled exception: {str(exc)}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method
        }
    )

    error_response = ErrorResponse(
        success=False,
        message="An unexpected error occurred",
        errors=[ErrorDetail(message="Internal server error", field=None, code="INTERNAL_ERROR")]
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(exclude_none=True)
    )


def register_exception_handlers(app: Any) -> None:
    """Register all exception handlers with the FastAPI app."""
    app.add_exception_handler(HabitAgentException, habit_agent_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(DocumentNotFound, document_not_found_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)

    logger.info("Exception handlers registered successfully")
