from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.api.routes.query import router as query_router
from app.api.routes.workflow import router as workflow_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(query_router)
api_router.include_router(workflow_router)
