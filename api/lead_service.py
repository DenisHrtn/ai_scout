import traceback

from fastapi import HTTPException

from agent.graph import app
from agent.language import detect_language_quick, invalid_lead_message, normalize_language
from agent.input_validation import is_invalid_lead_text
from agent.state import empty_overall_state
from api.schemas import LeadResponse


def process_lead_text(text: str) -> LeadResponse:
    if is_invalid_lead_text(text):
        lang = detect_language_quick(text)
        return LeadResponse(
            is_anomaly=False,
            budget=0,
            stack=[],
            language=lang,
            final_response=invalid_lead_message(lang),
        )

    initial_state = empty_overall_state(text)

    try:
        result_state = app.invoke(initial_state)
    except Exception as e:
        traceback.print_exc()
        tb = traceback.format_exc()
        summary = f"{type(e).__name__}: {e}".strip()
        detail = f"{summary}\n\nТрассировка:\n{tb}"
        raise HTTPException(status_code=500, detail=detail) from None

    is_anomaly = result_state.get("is_anomaly", False)
    budget_result = result_state.get("budget", 0)
    stack = result_state.get("stack", [])
    final_response = result_state.get("final_response", "")
    lang = normalize_language(result_state.get("language", "ru"))

    return LeadResponse(
        is_anomaly=is_anomaly,
        budget=budget_result,
        stack=stack,
        language=lang,
        final_response=final_response,
    )
