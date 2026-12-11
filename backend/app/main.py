import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db import close_pool, init_pool
from app.errors import HttpError, ValidationError
from app.lib.auth.csrf import csrf_middleware
from app.lib.auth.middleware import oidc_middleware
from app.lib.banner.banner_sync import banner_sync_worker
from app.lib.docs.admin_sharepoint_access import admin_access_worker
from app.lib.docs.review_access import review_access_worker
from app.lib.docs.storage_relocation import relocate_storage_task
from app.lib.email.email_worker import email_worker
from app.lib.samples.sample_setup import sample_setup_task
from app.routes import api_router
from app.routes.common import JSON_BODY_LIMIT, json_error_response

logger = logging.getLogger("app")

API_CONTENT_SECURITY_POLICY = "default-src 'none'; frame-ancestors 'self'"

# Defaults only: a handler that sets its own value (file CSP, photo caching) keeps it.
API_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
    "Content-Security-Policy": API_CONTENT_SECURITY_POLICY,
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-Frame-Options": "SAMEORIGIN",
}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_pool()
    workers = []
    try:
        workers = [
            asyncio.create_task(review_access_worker()),
            asyncio.create_task(admin_access_worker()),
            asyncio.create_task(banner_sync_worker()),
            asyncio.create_task(email_worker()),
            asyncio.create_task(sample_setup_task()),
            asyncio.create_task(relocate_storage_task()),
        ]
        yield
    finally:
        for worker in workers:
            worker.cancel()
            with suppress(asyncio.CancelledError):
                await worker
        await close_pool()


def create_app():
    application = FastAPI(
        lifespan=lifespan,
        redirect_slashes=False,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @application.middleware("http")
    async def require_oidc(request: Request, call_next):
        return await oidc_middleware(request, call_next)

    @application.middleware("http")
    async def block_cross_site_writes(request: Request, call_next):
        return await csrf_middleware(request, call_next)

    @application.middleware("http")
    async def limit_json_body(request: Request, call_next):
        content_type = request.headers.get("content-type", "")
        content_length = request.headers.get("content-length")

        if (
            content_length is not None
            and "multipart/form-data" not in content_type.lower()
        ):
            try:
                length = int(content_length)
            except ValueError:
                length = 0

            if length > JSON_BODY_LIMIT:
                return json_error_response(413, "Payload too large")

        return await call_next(request)

    @application.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)

        for name, value in API_SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)

        return response

    @application.exception_handler(HttpError)
    async def handle_http_error(_request: Request, exc: HttpError):
        return json_error_response(exc.status_code, str(exc))

    @application.exception_handler(ValidationError)
    async def handle_rule_error(_request: Request, exc: ValidationError):
        return json_error_response(400, str(exc))

    @application.exception_handler(StarletteHTTPException)
    async def handle_starlette_http_error(_request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404:
            return json_error_response(404, "Not found")

        message = exc.detail if isinstance(exc.detail, str) else "Request error"

        return json_error_response(exc.status_code, message)

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(_request: Request, _exc: RequestValidationError):
        return json_error_response(400, "Invalid request")

    @application.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception):
        logger.error("Unhandled exception", exc_info=(type(exc), exc, exc.__traceback__))

        return json_error_response(500, "Internal server error")

    @application.get("/")
    async def root():
        return PlainTextResponse("Hello world")

    application.include_router(api_router, prefix="/api")

    return application


app = create_app()
