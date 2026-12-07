import re
import time
import uuid

import structlog
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


class RequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        structlog.contextvars.clear_contextvars()
        supplied = request.headers.get("X-Request-ID")
        request_id = supplied if supplied and REQUEST_ID_PATTERN.fullmatch(supplied) else uuid.uuid4().hex
        structlog.contextvars.bind_contextvars(request_id=request_id)
        started = time.perf_counter()
        logger = structlog.get_logger("netpulse.http")

        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            duration_ms = round((time.perf_counter() - started) * 1000, 3)
            path_template = getattr(request.scope.get("route"), "path", None) or request.url.path
            logger.info(
                "request_completed",
                method=request.method,
                path_template=path_template,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
            return response
        except Exception as error:
            logger.exception("unexpected_request_error", exception_type=type(error).__name__)
            raise
        finally:
            structlog.contextvars.clear_contextvars()
