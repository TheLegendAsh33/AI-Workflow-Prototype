from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

from app.models.common import UseCase
from app.workflows.registry import get_use_case_definition


def build_context_payload(
    *,
    use_case: UseCase,
    user_context: Mapping[str, Any] | None = None,
    context_items: Sequence[str] | None = None,
    workflow_name: str | None = None,
    steps: Sequence[str] | None = None,
    constraints: Sequence[str] | None = None,
    variables: Mapping[str, Any] | None = None,
    metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    use_case_definition = get_use_case_definition(use_case)
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "use_case_profile": {
            "title": use_case_definition.title,
            "business_goal": use_case_definition.business_goal,
            "context_guidance": use_case_definition.context_guidance,
            "output_guidance": use_case_definition.output_guidance,
            "success_criteria": use_case_definition.success_criteria,
        },
        "user_context": dict(user_context or {}),
        "context_items": list(context_items or []),
        "workflow_name": workflow_name,
        "workflow_steps": list(steps or []),
        "constraints": list(constraints or []),
        "variables": dict(variables or {}),
        "metadata": dict(metadata or {}),
    }
