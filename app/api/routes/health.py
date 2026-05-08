from fastapi import APIRouter, Request

from app.models.common import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Service health check")
async def health_check(request: Request) -> HealthResponse:
    settings = request.app.state.settings
    return HealthResponse(
        status="healthy" if settings.is_llm_configured else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        provider=settings.llm_provider,
        model=settings.openai_model,
        llm_configured=settings.is_llm_configured,
    )
