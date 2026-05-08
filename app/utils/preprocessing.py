import re

from app.models.common import PreprocessedInput

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "our",
    "please",
    "should",
    "the",
    "to",
    "we",
    "with",
}


def preprocess_input(raw_text: str) -> PreprocessedInput:
    normalized_task = " ".join(raw_text.split())
    lowered = normalized_task.lower()
    keywords = _extract_keywords(lowered)
    warnings: list[str] = []

    if len(normalized_task.split()) < 5:
        warnings.append("The request is short, so the assistant may need to make assumptions.")

    if any(token in lowered for token in {"email", "draft", "reply", "subject line"}):
        detected_intent = "email_composition"
    elif any(token in lowered for token in {"workflow", "automate", "automation", "process"}):
        detected_intent = "workflow_planning"
    elif any(token in lowered for token in {"explain", "why", "what", "how", "analyze"}):
        detected_intent = "query_resolution"
    else:
        detected_intent = "knowledge_support"

    return PreprocessedInput(
        normalized_task=normalized_task,
        detected_intent=detected_intent,
        keywords=keywords,
        warnings=warnings,
    )


def _extract_keywords(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9_'-]+", text)
    keywords: list[str] = []
    for token in tokens:
        if len(token) <= 3 or token in STOP_WORDS:
            continue
        if token not in keywords:
            keywords.append(token)
        if len(keywords) == 8:
            break
    return keywords
