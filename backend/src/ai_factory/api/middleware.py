"""HTTP middleware for request-ID correlation and secret-redacted access logging."""

from __future__ import annotations

import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from ai_factory.logging_config import redact_secrets

access_logger = logging.getLogger("ai_factory.api.access")


class RequestIdAndLoggingMiddleware(BaseHTTPMiddleware):
    """Attach X-Request-ID and log structured, secret-redacted HTTP access records."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        incoming_id = request.headers.get("X-Request-ID", "").strip()
        request_id = incoming_id[:64] if incoming_id else str(uuid.uuid4())
        request.state.request_id = request_id

        settings = getattr(request.app.state, "settings", None)
        secrets = settings.secret_values() if settings is not None else []

        start = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000.0, 2)
            raw_target = (
                f"{request.url.path}?{request.url.query}" if request.url.query else request.url.path
            )
            safe_target = redact_secrets(raw_target, secrets)
            access_logger.info(
                "%s %s -> %d (%.2f ms) [request_id=%s]",
                request.method,
                safe_target,
                status_code,
                duration_ms,
                request_id,
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": safe_target,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                },
            )
