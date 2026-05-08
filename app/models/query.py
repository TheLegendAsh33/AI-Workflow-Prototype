from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.common import UseCase


class QueryRequest(BaseModel):
    task: str = Field(..., min_length=5, description="Natural language question or task.")
    use_case: UseCase = Field(
        default=UseCase.QUERY_RESOLUTION,
        description="Choose a prompt strategy aligned to the request type.",
    )
    user_context: dict[str, Any] = Field(
        default_factory=dict,
        description="Structured context such as product, customer, or domain metadata.",
    )
    context_items: list[str] = Field(
        default_factory=list,
        description="Relevant facts, notes, or snippets to inject into the prompt.",
    )
    tone: str | None = Field(default=None, description="Preferred tone for the response.")
    desired_output: str | None = Field(
        default=None,
        description="Optional description of the desired output format or depth.",
    )
    max_output_tokens: int | None = Field(default=None, ge=100, le=4000)
    metadata: dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "task": "Explain why our onboarding emails have a lower click-through rate this week and suggest next steps.",
                "use_case": "query_resolution",
                "user_context": {
                    "team": "growth",
                    "region": "US",
                    "channel": "email",
                },
                "context_items": [
                    "CTR dropped from 6.2% to 3.8% after the new subject line rollout.",
                    "Open rate stayed stable at 41%.",
                    "The CTA button text changed from 'Start setup' to 'Finish setup today'.",
                ],
                "tone": "clear and business-friendly",
                "desired_output": "Give a concise explanation with recommended actions.",
                "max_output_tokens": 800,
            }
        }
    )
