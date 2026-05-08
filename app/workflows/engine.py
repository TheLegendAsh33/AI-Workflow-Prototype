from time import perf_counter
from typing import Any

from app.core.config import Settings
from app.core.logging import get_logger
from app.models.common import AssistantResponse, PipelineStepName, PipelineTrace, UseCase
from app.models.query import QueryRequest
from app.models.workflow import WorkflowRequest
from app.prompts.templates import build_prompt_bundle
from app.services.llm_service import OpenAILLMService
from app.utils.context import build_context_payload
from app.utils.formatting import build_response_text, parse_structured_response
from app.utils.preprocessing import preprocess_input

logger = get_logger(__name__)


class WorkflowEngine:
    def __init__(self, settings: Settings, llm_service: OpenAILLMService) -> None:
        self._settings = settings
        self._llm_service = llm_service

    async def process_query(self, request: QueryRequest, *, request_id: str) -> AssistantResponse:
        return await self._run_pipeline(
            request_id=request_id,
            use_case=request.use_case,
            task=request.task,
            tone=request.tone,
            desired_output=request.desired_output,
            max_output_tokens=request.max_output_tokens,
            context_builder_kwargs={
                "user_context": request.user_context,
                "context_items": request.context_items,
                "metadata": request.metadata,
            },
        )

    async def process_workflow(
        self,
        request: WorkflowRequest,
        *,
        request_id: str,
    ) -> AssistantResponse:
        task = f"Workflow name: {request.workflow_name}\nGoal: {request.goal}"
        return await self._run_pipeline(
            request_id=request_id,
            use_case=request.use_case,
            task=task,
            tone=request.tone,
            desired_output=request.desired_output,
            max_output_tokens=request.max_output_tokens,
            context_builder_kwargs={
                "workflow_name": request.workflow_name,
                "steps": request.steps,
                "constraints": request.constraints,
                "variables": request.variables,
                "context_items": request.context_items,
            },
        )

    async def _run_pipeline(
        self,
        *,
        request_id: str,
        use_case: UseCase,
        task: str,
        tone: str | None,
        desired_output: str | None,
        max_output_tokens: int | None,
        context_builder_kwargs: dict[str, Any],
    ) -> AssistantResponse:
        pipeline_trace: list[PipelineTrace] = []

        preprocessing_started = perf_counter()
        preprocessed_input = preprocess_input(task)
        pipeline_trace.append(
            PipelineTrace(
                step=PipelineStepName.INPUT_PREPROCESSING,
                duration_ms=_duration_ms(preprocessing_started),
                notes=[
                    f"intent={preprocessed_input.detected_intent}",
                    f"keywords={len(preprocessed_input.keywords)}",
                ],
            )
        )

        context_started = perf_counter()
        context_payload = build_context_payload(use_case=use_case, **context_builder_kwargs)
        pipeline_trace.append(
            PipelineTrace(
                step=PipelineStepName.CONTEXT_ENRICHMENT,
                duration_ms=_duration_ms(context_started),
                notes=[
                    f"context_items={len(context_payload.get('context_items', []))}",
                    f"workflow_steps={len(context_payload.get('workflow_steps', []))}",
                ],
            )
        )

        prompt_started = perf_counter()
        prompt_bundle = build_prompt_bundle(
            task=task,
            use_case=use_case,
            preprocessed_input=preprocessed_input,
            context_payload=context_payload,
            tone=tone,
            desired_output=desired_output,
            prompt_optimization_rounds=self._settings.prompt_optimization_rounds,
        )
        pipeline_trace.append(
            PipelineTrace(
                step=PipelineStepName.STRUCTURED_PROMPT_GENERATION,
                duration_ms=_duration_ms(prompt_started),
                notes=prompt_bundle.optimization_notes,
            )
        )

        llm_started = perf_counter()
        llm_response = await self._llm_service.generate_response(
            prompt_bundle=prompt_bundle,
            max_output_tokens=max_output_tokens,
            request_id=request_id,
        )
        pipeline_trace.append(
            PipelineTrace(
                step=PipelineStepName.LLM_RESPONSE_GENERATION,
                duration_ms=_duration_ms(llm_started),
                notes=[f"response_id={llm_response.response_id}"],
            )
        )

        formatting_started = perf_counter()
        formatted_response = parse_structured_response(llm_response.output_text)
        response_text = build_response_text(formatted_response)
        pipeline_trace.append(
            PipelineTrace(
                step=PipelineStepName.RESPONSE_FORMATTING,
                duration_ms=_duration_ms(formatting_started),
                notes=["Structured JSON parsed and rendered into display text."],
            )
        )

        logger.info("Workflow completed successfully. request_id=%s use_case=%s", request_id, use_case.value)

        return AssistantResponse(
            request_id=request_id,
            use_case=use_case,
            provider=llm_response.provider,
            model=llm_response.model,
            response_text=response_text,
            formatted_response=formatted_response,
            pipeline_trace=pipeline_trace,
            metadata={
                "intent": preprocessed_input.detected_intent,
                "keywords": preprocessed_input.keywords,
                "warnings": preprocessed_input.warnings,
                "usage": llm_response.usage,
                "llm_response_id": llm_response.response_id,
            },
        )


def _duration_ms(start_time: float) -> int:
    return int((perf_counter() - start_time) * 1000)
