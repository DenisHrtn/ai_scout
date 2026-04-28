from langchain_core.messages import HumanMessage, SystemMessage

from agent.extraction_guards import (
    clean_stack,
    normalize_budget,
    normalize_it_developer_role,
)
from agent.language import detect_language_quick, normalize_language
from agent.llm import get_extractor_chain
from agent.prompts import EXTRACTOR_SYSTEM_PROMPT
from agent.schemas import ExtractionSchema
from agent.state import AgentState


def extractor_node(state: AgentState) -> dict:
    raw_text: str = state["raw_text"]
    if not raw_text.strip():
        return {
            "stack": [],
            "budget": 0,
            "task_summary": "",
            "is_it_developer_role": False,
            "language": detect_language_quick(raw_text),
        }

    messages = [
        SystemMessage(content=EXTRACTOR_SYSTEM_PROMPT),
        HumanMessage(content=raw_text),
    ]

    chain = get_extractor_chain()
    result: ExtractionSchema = chain.invoke(messages)

    stack = clean_stack(result.stack)
    lang = normalize_language(result.language)

    return {
        "is_it_developer_role": normalize_it_developer_role(
            raw_text=raw_text,
            llm_value=result.is_it_developer_role,
            stack=stack,
        ),
        "stack": stack,
        "budget": normalize_budget(raw_text, result.budget),
        "task_summary": result.task_summary,
        "language": lang,
    }


if __name__ == "__main__":
    from langgraph.graph import END, START, StateGraph

    TEST_RAW_TEXT = (
        "Ищем Senior Python разработчика со знанием FastAPI и PostgreSQL "
        "для доработки бэкенда маркетплейса. Вилка до 350 000 рублей на руки."
    )

    graph_builder = StateGraph(AgentState)
    graph_builder.add_node("extractor_node", extractor_node)
    graph_builder.add_edge(START, "extractor_node")
    graph_builder.add_edge("extractor_node", END)
    graph = graph_builder.compile()

    initial_state: AgentState = {
        "raw_text": TEST_RAW_TEXT,
        "stack": [],
        "budget": 0,
        "task_summary": "",
        "is_it_developer_role": False,
        "language": "ru",
    }
    result = graph.invoke(initial_state)

    print("\n" + "=" * 60)
    print("Результат экстрактора AI-Скаут")
    print("=" * 60)
    print(f"\nИсходный текст:\n{TEST_RAW_TEXT}\n")
    print("-" * 60)
    print("Извлечённые данные:")
    print("-" * 60)
    print(f"  Стек:        {result.get('stack', [])}")
    print(f"  Бюджет:      {result.get('budget', 0)}")
    print(f"  Суть задачи: {result.get('task_summary', '')}")
    print("=" * 60 + "\n")
