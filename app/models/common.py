from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class UseCase(str, Enum):
    QUERY_RESOLUTION = "query_resolution"
    TASK_AUTOMATION = "task_automation"
    EMAIL_DRAFTING = "email_drafting"
    KNOWLEDGE_ASSISTANT = "knowledge_assistant"


class PipelineStepName(str, Enum):
    INPUT_PREPROCESSING = "input_preprocessing"
    CONTEXT_ENRICHMENT = "context_enrichment"
    STRUCTURED_PROMPT_GENERATION = "structured_prompt_generation"
    LLM_RESPONSE_GENERATION = "llm_response_generation"
    RESPONSE_FORMATTING = "response_formatting"


class FewShotExample(BaseModel):
    input_text: str
    ideal_output: str


class PreprocessedInput(BaseModel):
    normalized_task: str
    detected_intent: str
    keywords: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class PromptBundle(BaseModel):
    use_case: UseCase
    system_prompt: str
    user_prompt: str
    few_shot_examples: list[FewShotExample] = Field(default_factory=list)
    optimization_notes: list[str] = Field(default_factory=list)
    context_snapshot: dict[str, Any] = Field(default_factory=dict)


class FormattedResponse(BaseModel):
    summary: str
    answer: str
    action_items: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    confidence: Literal["low", "medium", "high"] = "medium"


class PipelineTrace(BaseModel):
    step: PipelineStepName
    duration_ms: int = 0
    notes: list[str] = Field(default_factory=list)


class AssistantResponse(BaseModel):
    request_id: str
    success: bool = True
    use_case: UseCase
    provider: str
    model: str
    response_text: str
    formatted_response: FormattedResponse
    pipeline_trace: list[PipelineTrace] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    provider: str
    model: str
    llm_configured: bool
