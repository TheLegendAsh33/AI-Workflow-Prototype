from uuid import uuid4

from fastapi import APIRouter, Request

from app.models.common import AssistantResponse
from app.models.workflow import WorkflowRequest

router = APIRouter(tags=["workflow"])


@router.post("/workflow", response_model=AssistantResponse, summary="Run an AI workflow")
async def run_workflow(payload: WorkflowRequest, request: Request) -> AssistantResponse:
    workflow_engine = request.app.state.workflow_engine
    request_id = getattr(request.state, "request_id", str(uuid4()))
    return await workflow_engine.process_workflow(payload, request_id=request_id)
