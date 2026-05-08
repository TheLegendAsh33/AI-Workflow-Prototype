from dataclasses import dataclass

from app.models.common import UseCase


@dataclass(frozen=True)
class UseCaseDefinition:
    title: str
    business_goal: str
    context_guidance: str
    output_guidance: str
    success_criteria: list[str]


USE_CASE_REGISTRY: dict[UseCase, UseCaseDefinition] = {
    UseCase.QUERY_RESOLUTION: UseCaseDefinition(
        title="Query Resolution Assistant",
        business_goal="Answer natural language questions with practical reasoning and next steps.",
        context_guidance="Use supplied metrics, facts, or snippets as the highest-priority evidence.",
        output_guidance="Give a direct answer first, then support it with actionable recommendations.",
        success_criteria=[
            "The answer is easy to scan.",
            "Assumptions are explicit.",
            "Recommendations are immediately usable.",
        ],
    ),
    UseCase.TASK_AUTOMATION: UseCaseDefinition(
        title="Task Automation Workflow",
        business_goal="Turn a business task into a reusable workflow or automation plan.",
        context_guidance="Highlight triggers, checkpoints, exception paths, and human approvals.",
        output_guidance="Structure output so a product or operations team can implement it.",
        success_criteria=[
            "The workflow is sequenced logically.",
            "Risks and exception paths are clear.",
            "Next actions map cleanly to implementation work.",
        ],
    ),
    UseCase.EMAIL_DRAFTING: UseCaseDefinition(
        title="Email Drafting Assistant",
        business_goal="Generate polished professional emails with clear purpose and tone.",
        context_guidance="Use the supplied context to personalize the message without inventing facts.",
        output_guidance="Return copy that is ready to review, edit, and send.",
        success_criteria=[
            "The subject line is clear.",
            "The tone matches the request.",
            "The email has a clear CTA.",
        ],
    ),
    UseCase.KNOWLEDGE_ASSISTANT: UseCaseDefinition(
        title="Knowledge Assistant",
        business_goal="Synthesize domain knowledge, notes, and context into a useful answer.",
        context_guidance="Prefer provided documents or notes before general guidance.",
        output_guidance="Separate known information from inferred guidance when possible.",
        success_criteria=[
            "Key facts are synthesized clearly.",
            "Unknowns are identified.",
            "Follow-up actions close the knowledge gap.",
        ],
    ),
}


def get_use_case_definition(use_case: UseCase) -> UseCaseDefinition:
    return USE_CASE_REGISTRY[use_case]
