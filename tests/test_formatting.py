from app.utils.formatting import build_response_text, parse_structured_response


def test_parse_structured_response_handles_json() -> None:
    raw = """
    {
      "summary": "A concise summary.",
      "answer": "A longer answer.",
      "action_items": ["Do one thing", "Do another thing"],
      "assumptions": [],
      "confidence": "high"
    }
    """
    formatted = parse_structured_response(raw)
    assert formatted.summary == "A concise summary."
    assert formatted.confidence == "high"


def test_build_response_text_renders_sections() -> None:
    formatted = parse_structured_response(
        '{"summary":"Summary text","answer":"Answer text","action_items":["Act"],"assumptions":["Assume"],"confidence":"medium"}'
    )
    rendered = build_response_text(formatted)
    assert "Summary" in rendered
    assert "Action Items" in rendered
