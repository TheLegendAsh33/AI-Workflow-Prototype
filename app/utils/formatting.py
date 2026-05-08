import json

from app.models.common import FormattedResponse


def assistant_response_json_schema() -> dict:
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "summary": {"type": "string"},
            "answer": {"type": "string"},
            "action_items": {
                "type": "array",
                "items": {"type": "string"},
            },
            "assumptions": {
                "type": "array",
                "items": {"type": "string"},
            },
            "confidence": {
                "type": "string",
                "enum": ["low", "medium", "high"],
            },
        },
        "required": ["summary", "answer", "action_items", "assumptions", "confidence"],
    }


def parse_structured_response(raw_output_text: str) -> FormattedResponse:
    try:
        payload = json.loads(raw_output_text)
        return FormattedResponse.model_validate(payload)
    except Exception:
        return build_fallback_response(raw_output_text)


def build_response_text(formatted_response: FormattedResponse) -> str:
    sections = [
        f"Summary\n{formatted_response.summary}",
        f"Answer\n{formatted_response.answer}",
    ]

    if formatted_response.action_items:
        sections.append(
            "Action Items\n" + "\n".join(f"- {item}" for item in formatted_response.action_items)
        )

    if formatted_response.assumptions:
        sections.append(
            "Assumptions\n" + "\n".join(f"- {item}" for item in formatted_response.assumptions)
        )

    sections.append(f"Confidence\n{formatted_response.confidence.title()}")
    return "\n\n".join(sections)


def build_fallback_response(raw_output_text: str) -> FormattedResponse:
    cleaned_text = raw_output_text.strip()
    summary = cleaned_text.splitlines()[0][:180] if cleaned_text else "No summary available."
    return FormattedResponse(
        summary=summary or "No summary available.",
        answer=cleaned_text or "The model returned an empty response.",
        action_items=[],
        assumptions=["The model response was not valid structured JSON, so a fallback formatter was used."],
        confidence="low",
    )
