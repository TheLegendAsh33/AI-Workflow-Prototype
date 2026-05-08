from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.core.logging import configure_logging, get_logger
from app.services.llm_service import OpenAILLMService
from app.workflows.engine import WorkflowEngine

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)

    llm_service = OpenAILLMService(settings)
    app.state.settings = settings
    app.state.llm_service = llm_service
    app.state.workflow_engine = WorkflowEngine(settings, llm_service)

    logger.info("Application startup complete.")
    try:
        yield
    finally:
        await llm_service.aclose()
        logger.info("Application shutdown complete.")


def create_app() -> FastAPI:
    settings: Settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="A modular FastAPI backend for AI workflow orchestration.",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        request.state.request_id = request_id
        start_time = perf_counter()
        response = await call_next(request)
        duration_ms = int((perf_counter() - start_time) * 1000)
        response.headers["X-Request-ID"] = request_id
        logger.info("%s %s completed in %sms", request.method, request.url.path, duration_ms)
        return response

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning("Handled application error. request_id=%s code=%s", request_id, exc.code)
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "request_id": request_id,
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                },
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "request_id": request_id,
                "error": {
                    "code": "validation_error",
                    "message": "Request validation failed.",
                    "details": exc.errors(),
                },
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.exception("Unhandled exception. request_id=%s", request_id)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "request_id": request_id,
                "error": {
                    "code": "internal_server_error",
                    "message": "An unexpected error occurred.",
                },
            },
        )

    app.include_router(api_router)
    return app


app = create_app()
