"""Domain exceptions and RFC 7807 application/problem+json handlers."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from ai_factory.api.schemas import ProblemDetail
from ai_factory.logging_config import redact_object, redact_secrets

logger = logging.getLogger(__name__)

PROBLEM_MEDIA_TYPE = "application/problem+json"
PROBLEM_BASE_URI = "https://ai-factory.local/problems"


class APIProblemError(Exception):
    """Base domain error rendered as an RFC 7807 problem+json response."""

    def __init__(
        self,
        *,
        status_code: int,
        title: str,
        detail: str,
        problem_type: str,
        errors: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.title = title
        self.detail = detail
        self.problem_type = problem_type
        self.errors = errors


class NotFoundError(APIProblemError):
    """Raised when a requested resource does not exist."""

    def __init__(self, detail: str, *, title: str = "Resource Not Found") -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            title=title,
            detail=detail,
            problem_type=f"{PROBLEM_BASE_URI}/not-found",
        )


class ConflictError(APIProblemError):
    """Raised when creating or updating a resource violates uniqueness rules."""

    def __init__(self, detail: str, *, title: str = "Resource Conflict") -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            title=title,
            detail=detail,
            problem_type=f"{PROBLEM_BASE_URI}/conflict",
        )


class InvalidWorkspaceError(APIProblemError):
    """Raised when a workspace slug or path fails jailing or safety validation."""

    def __init__(self, detail: str, *, title: str = "Invalid Workspace Path") -> None:
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            title=title,
            detail=detail,
            problem_type=f"{PROBLEM_BASE_URI}/invalid-workspace-path",
        )


def _request_secrets(request: Request) -> list[str]:
    settings = getattr(request.app.state, "settings", None)
    if settings is not None and hasattr(settings, "secret_values"):
        return list(settings.secret_values())
    return []


def _problem_response(
    request: Request,
    *,
    status_code: int,
    title: str,
    detail: str,
    problem_type: str,
    errors: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    secrets = _request_secrets(request)
    request_id = getattr(request.state, "request_id", None)
    safe_detail = redact_secrets(detail, secrets)
    safe_errors = redact_object(errors, secrets) if errors is not None else None
    payload = ProblemDetail(
        type=problem_type,
        title=title,
        status=status_code,
        detail=safe_detail,
        instance=str(request.url.path),
        request_id=request_id,
        errors=safe_errors,
    )
    headers = {"X-Request-ID": request_id} if request_id else None
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(exclude_none=True),
        media_type=PROBLEM_MEDIA_TYPE,
        headers=headers,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global RFC 7807 problem+json exception handlers to the FastAPI app."""

    @app.exception_handler(APIProblemError)
    async def handle_api_problem(request: Request, exc: APIProblemError) -> JSONResponse:
        return _problem_response(
            request,
            status_code=exc.status_code,
            title=exc.title,
            detail=exc.detail,
            problem_type=exc.problem_type,
            errors=exc.errors,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        formatted_errors: list[dict[str, Any]] = []
        for err in exc.errors():
            formatted_errors.append(
                {
                    "loc": [str(part) for part in err.get("loc", ())],
                    "msg": str(err.get("msg", "Invalid value")),
                    "type": str(err.get("type", "validation_error")),
                }
            )
        return _problem_response(
            request,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            title="Request Validation Failed",
            detail="One or more request parameters failed validation.",
            problem_type=f"{PROBLEM_BASE_URI}/validation-error",
            errors=formatted_errors,
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        return _problem_response(
            request,
            status_code=exc.status_code,
            title="HTTP Error",
            detail=detail,
            problem_type=f"{PROBLEM_BASE_URI}/http-{exc.status_code}",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        secrets = _request_secrets(request)
        logger.error(
            "Unhandled server exception on %s %s: %s",
            request.method,
            request.url.path,
            redact_secrets(repr(exc), secrets),
            extra={"request_id": getattr(request.state, "request_id", None)},
        )
        return _problem_response(
            request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            title="Internal Server Error",
            detail="An unexpected error occurred while processing the request.",
            problem_type=f"{PROBLEM_BASE_URI}/internal-error",
        )
