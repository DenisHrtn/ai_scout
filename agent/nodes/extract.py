from typing import cast

from agent.extractor import extractor_node
from agent.input_validation import is_invalid_lead_text
from agent.language import (
    detect_language_quick,
    invalid_lead_message,
    non_profile_message,
)
from agent.state import AgentState, OverallState


def node_extract(state: OverallState) -> dict:
    raw = state.get("raw_text", "")
    lang_preview = detect_language_quick(raw)

    if is_invalid_lead_text(raw):
        return {
            "stack": [],
            "budget": 0,
            "task_summary": "",
            "is_it_developer_role": False,
            "language": lang_preview,
            "final_response": invalid_lead_message(lang_preview),
        }

    result = extractor_node(cast(AgentState, state))
    lang = result.get("language", lang_preview)
    result["language"] = lang

    if not result.get("is_it_developer_role", False):
        result["final_response"] = non_profile_message(lang)

    return result
