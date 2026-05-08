from uuid import uuid4

from fastapi import APIRouter, Request

from app.models.common import AssistantResponse
from app.models.query import QueryRequest

router = APIRouter(tags=["query"])


@router.post("/query", response_model=AssistantResponse, summary="Submit a natural language query")
async def submit_query(payload: QueryRequest, request: Request) -> AssistantResponse:
    workflow_engine = request.app.state.workflow_engine
    request_id = getattr(request.state, "request_id", str(uuid4()))
    return await workflow_engine.process_query(payload, request_id=request_id)
