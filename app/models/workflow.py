from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.common import UseCase


class WorkflowRequest(BaseModel):
    workflow_name: str = Field(..., min_length=3, description="Name of the workflow being executed.")
    goal: str = Field(..., min_length=5, description="Natural language workflow objective.")
    use_case: UseCase = Field(default=UseCase.TASK_AUTOMATION)
    steps: list[str] = Field(
        default_factory=list,
        description="Optional known workflow steps or handoff stages.",
    )
    constraints: list[str] = Field(
        default_factory=list,
        description="Policies, deadlines, tools, or limits the assistant should respect.",
    )
    variables: dict[str, Any] = Field(
        default_factory=dict,
        description="Workflow variables or dynamic parameters for execution planning.",
    )
    context_items: list[str] = Field(default_factory=list)
    tone: str | None = Field(default=None)
    desired_output: str | None = Field(default=None)
    max_output_tokens: int | None = Field(default=None, ge=100, le=4000)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "workflow_name": "customer_follow_up_automation",
                "goal": "Create a workflow plan for triaging inbound support tickets and drafting the first customer reply.",
                "use_case": "task_automation",
                "steps": [
                    "Classify incoming ticket by urgency and topic.",
                    "Pull product notes for the matching topic.",
                    "Draft the first response for an agent to review.",
                ],
                "constraints": [
                    "Escalate security and billing issues immediately.",
                    "Do not promise refunds or engineering fixes automatically.",
                ],
                "variables": {
                    "support_hours": "09:00-18:00 UTC",
                    "target_first_response_sla": "30 minutes",
                },
                "context_items": [
                    "Tickets come from Zendesk and email.",
                    "Tier 1 agents prefer short, copy-ready first drafts.",
                ],
                "tone": "operational and practical",
                "desired_output": "Return a workflow plan with checkpoints, risks, and next actions.",
                "max_output_tokens": 1000,
            }
        }
    )
