from langgraph.graph import END, START, StateGraph

from agent.nodes import (
    node_extract,
    node_generate,
    node_rag,
    node_stats,
    route_after_extract,
    route_after_stats,
)
from agent.state import OverallState, empty_overall_state

graph_builder = StateGraph(OverallState)

graph_builder.add_node("extract", node_extract)
graph_builder.add_node("stats", node_stats)
graph_builder.add_node("rag", node_rag)
graph_builder.add_node("generate", node_generate)

graph_builder.add_edge(START, "extract")
graph_builder.add_conditional_edges(
    "extract",
    route_after_extract,
    path_map={"stats": "stats", "__end__": END},
)
graph_builder.add_conditional_edges(
    "stats",
    route_after_stats,
    path_map={"rag": "rag", "__end__": END},
)
graph_builder.add_edge("rag", "generate")
graph_builder.add_edge("generate", END)

app = graph_builder.compile()

__all__ = ["app", "OverallState", "empty_overall_state"]


if __name__ == "__main__":
    TEST_TEXT = "Ищем питониста на бэкенд с БД, бюджет 120000 руб"

    initial_state = empty_overall_state(TEST_TEXT)

    print("\n" + "=" * 60)
    print("AI-Скаут: Полный прогон графа")
    print("=" * 60)
    print(f"\nВход: «{TEST_TEXT}»\n")

    result = app.invoke(initial_state)

    print("-" * 60)
    print("ФИНАЛЬНЫЙ ОТКЛИК:")
    print("-" * 60)
    print(result.get("final_response", "(не сгенерирован)"))
    print("=" * 60 + "\n")
