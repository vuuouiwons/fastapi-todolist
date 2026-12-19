from fastapi import FastAPI
from fastapi import Request
from fastapi import status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class DomainError(Exception):
    """Base exception for application domain errors."""

    def __init__(self, message: str = "A domain error occurred") -> None:
        super().__init__(message)
        self.message = message


class EntityNotFoundError(DomainError):
    """Raised when a requested domain entity cannot be found by its identifier."""

    def __init__(self, message: str = "Resource Not Found") -> None:
        super().__init__(message)


class ConflictError(DomainError):
    """Raised when a uniqueness or state conflict occurs (e.g., duplicate email)."""

    def __init__(self, message: str = "Conflict occurred") -> None:
        super().__init__(message)


class DomainValidationError(DomainError):
    """Raised when a domain business rule or input invariant is violated."""

    def __init__(self, message: str = "Validation error") -> None:
        super().__init__(message)


class AuthenticationError(DomainError):
    """Raised when user login credentials are invalid."""

    def __init__(self, message: str = "Invalid credentials") -> None:
        super().__init__(message)


class UnauthorizedError(DomainError):
    """Raised when authentication credentials or JWT tokens are missing or invalid."""

    def __init__(
        self,
        message: str = "Unauthorized / Missing or Invalid JWT Token",
    ) -> None:
        super().__init__(message)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global HTTP exception handlers translating errors into ErrorResponseDto payloads."""

    @app.exception_handler(RequestValidationError)
    def handle_request_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        errors = exc.errors()
        first_error = errors[0] if errors else None
        error_message = first_error.get("msg") if first_error else "Validation error"
        field_path = (
            ".".join(str(location) for location in first_error.get("loc", []))
            if first_error
            else ""
        )
        detail = f"{field_path}: {error_message}" if field_path else str(error_message)
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": detail},
        )

    @app.exception_handler(EntityNotFoundError)
    def handle_entity_not_found(
        request: Request,
        exc: EntityNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": exc.message},
        )

    @app.exception_handler(ConflictError)
    def handle_conflict_error(
        request: Request,
        exc: ConflictError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": exc.message},
        )

    @app.exception_handler(AuthenticationError)
    def handle_authentication_error(
        request: Request,
        exc: AuthenticationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": exc.message},
        )

    @app.exception_handler(UnauthorizedError)
    def handle_unauthorized_error(
        request: Request,
        exc: UnauthorizedError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": exc.message},
        )

    @app.exception_handler(DomainValidationError)
    def handle_domain_validation(
        request: Request,
        exc: DomainValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": exc.message},
        )

    @app.exception_handler(HTTPException)
    def handle_http_exception(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else "An HTTP error occurred"
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": detail},
        )

    @app.exception_handler(DomainError)
    def handle_generic_domain_error(
        request: Request,
        exc: DomainError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": exc.message},
        )
