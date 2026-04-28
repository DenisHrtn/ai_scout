from langchain_core.messages import HumanMessage, SystemMessage

from agent.llm import build_generator_llm
from agent.language import non_profile_message, normalize_language, strict_rag_no_knowledge_message
from agent.prompts import build_generator_prompt, build_generator_system_prompt
from agent.state import OverallState

GENERIC_STACK_TERMS = {
    "python",
    "javascript",
    "js",
    "typescript",
    "ts",
}

FORBIDDEN_RESPONSE_PHRASES_RU = (
    "уважаемый клиент",
    "мне приятно",
    "спасибо, что обратили внимание",
    "предлагаю свою кандидатуру",
    "прошу рассмотреть мою кандидатуру",
    "быстро разберусь",
    "инженерный подход позволит",
    "мой инженерный подход",
)

FORBIDDEN_RESPONSE_PHRASES_EN = (
    "dear hiring manager",
    "i hereby apply",
    "i am writing to express",
    "to whom it may concern",
)


def node_generate(state: OverallState) -> dict:
    if not state.get("is_it_developer_role", False):
        lang = normalize_language(state.get("language"))
        return {
            "final_response": state.get("final_response")
            or non_profile_message(lang),
        }

    raw_text = state.get("raw_text", "")
    stack = state.get("stack", [])
    budget = state.get("budget", 0)
    task_summary = state.get("task_summary", "")
    lang = normalize_language(state.get("language"))

    relevant_cases = _strict_stack_match_cases(
        stack=stack,
        cases=state.get("relevant_cases", []),
    )
    if not relevant_cases:
        return {"final_response": strict_rag_no_knowledge_message(lang)}

    prompt = build_generator_prompt(
        raw_text=raw_text,
        stack=stack,
        budget=budget,
        task_summary=task_summary,
        relevant_cases=relevant_cases,
        language=lang,
    )

    llm = build_generator_llm()
    system_text = build_generator_system_prompt(lang)
    response = llm.invoke(
        [
            SystemMessage(content=system_text),
            HumanMessage(content=prompt),
        ]
    )
    final_response = response.content if hasattr(response, "content") else str(response)

    return {"final_response": _clean_final_response(final_response, lang)}


def _strict_stack_match_cases(stack: list[str], cases: list[str]) -> list[str]:
    if not stack or not cases:
        return []

    normalized_stack = {item.strip().lower() for item in stack if item.strip()}
    salient_terms = normalized_stack - GENERIC_STACK_TERMS
    terms_to_match = salient_terms or normalized_stack

    filtered: list[str] = []
    for case in cases:
        case_lower = case.lower()
        if any(term in case_lower for term in terms_to_match):
            filtered.append(case)

    return filtered


def _clean_final_response(text: str, language: str) -> str:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    cleaned: list[str] = []

    forb = (
        FORBIDDEN_RESPONSE_PHRASES_EN
        if language == "en"
        else FORBIDDEN_RESPONSE_PHRASES_RU + FORBIDDEN_RESPONSE_PHRASES_EN
    )

    for paragraph in paragraphs:
        normalized = paragraph.lower()
        if any(phrase in normalized for phrase in forb):
            continue
        cleaned.append(paragraph)

    return "\n\n".join(cleaned).strip() or text.strip()
