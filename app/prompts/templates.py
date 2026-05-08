import json
from typing import Any

from app.models.common import PreprocessedInput, PromptBundle, UseCase
from app.prompts.examples import FEW_SHOT_EXAMPLES
from app.prompts.system_prompts import BASE_SYSTEM_PROMPT, USE_CASE_SYSTEM_PROMPTS


def build_prompt_bundle(
    *,
    task: str,
    use_case: UseCase,
    preprocessed_input: PreprocessedInput,
    context_payload: dict[str, Any],
    tone: str | None,
    desired_output: str | None,
    prompt_optimization_rounds: int,
) -> PromptBundle:
    optimization_notes = _build_optimization_notes(
        use_case=use_case,
        preprocessed_input=preprocessed_input,
        context_payload=context_payload,
        tone=tone,
        desired_output=desired_output,
        rounds=prompt_optimization_rounds,
    )
    user_prompt = _compose_user_prompt(
        task=task,
        use_case=use_case,
        preprocessed_input=preprocessed_input,
        context_payload=context_payload,
        tone=tone,
        desired_output=desired_output,
        optimization_notes=optimization_notes,
    )
    return PromptBundle(
        use_case=use_case,
        system_prompt="\n\n".join([BASE_SYSTEM_PROMPT, USE_CASE_SYSTEM_PROMPTS[use_case]]),
        user_prompt=user_prompt,
        few_shot_examples=FEW_SHOT_EXAMPLES.get(use_case, []),
        optimization_notes=optimization_notes,
        context_snapshot=context_payload,
    )


def _compose_user_prompt(
    *,
    task: str,
    use_case: UseCase,
    preprocessed_input: PreprocessedInput,
    context_payload: dict[str, Any],
    tone: str | None,
    desired_output: str | None,
    optimization_notes: list[str],
) -> str:
    examples = FEW_SHOT_EXAMPLES.get(use_case, [])
    example_block = "\n\n".join(
        [
            f"Example {index}\nInput: {example.input_text}\nIdeal JSON: {example.ideal_output}"
            for index, example in enumerate(examples, start=1)
        ]
    )
    serialized_context = json.dumps(context_payload, indent=2, sort_keys=True, default=str)
    optimization_block = "\n".join(f"- {note}" for note in optimization_notes)
    keywords = ", ".join(preprocessed_input.keywords) if preprocessed_input.keywords else "none"
    warnings = ", ".join(preprocessed_input.warnings) if preprocessed_input.warnings else "none"

    return f"""
# Request
Original task: {task}
Normalized task: {preprocessed_input.normalized_task}
Use case: {use_case.value}
Detected intent: {preprocessed_input.detected_intent}
Keywords: {keywords}
Warnings: {warnings}
Tone preference: {tone or "professional and clear"}
Desired output: {desired_output or "Provide a useful answer that fits the response schema."}

# Context
{serialized_context}

# Few-Shot Examples
{example_block or "No few-shot examples were supplied for this use case."}

# Prompt Optimization Directives
{optimization_block}

# Output Rules
- Follow the provided JSON schema exactly.
- Put the main deliverable in the `answer` field.
- Use `action_items` for concrete next steps.
- Use `assumptions` only when you had to infer something important.
- Keep the response practical for real business use.
""".strip()


def _build_optimization_notes(
    *,
    use_case: UseCase,
    preprocessed_input: PreprocessedInput,
    context_payload: dict[str, Any],
    tone: str | None,
    desired_output: str | None,
    rounds: int,
) -> list[str]:
    notes = [
        "Prioritize supplied context before using general knowledge.",
        "Be explicit about assumptions instead of hiding uncertainty.",
    ]

    if rounds >= 1:
        notes.append("Lead with the most decision-useful insight before supporting detail.")

    if rounds >= 2 and context_payload.get("context_items"):
        notes.append("Reference the provided context items when they materially support the answer.")

    if rounds >= 2 and len(preprocessed_input.normalized_task.split()) < 10:
        notes.append("Because the request is brief, choose the narrowest reasonable interpretation.")

    if rounds >= 2 and tone:
        notes.append(f"Match this requested tone where appropriate: {tone}.")

    if rounds >= 3 and desired_output:
        notes.append(f"Shape the response to satisfy this desired output: {desired_output}.")

    if use_case == UseCase.EMAIL_DRAFTING:
        notes.append("Ensure the answer includes a subject line and a polished email body.")
    elif use_case == UseCase.TASK_AUTOMATION:
        notes.append("Structure recommendations so they can be mapped into an automation backlog.")
    elif use_case == UseCase.KNOWLEDGE_ASSISTANT:
        notes.append("Separate confirmed information from inferred guidance whenever possible.")

    return notes
