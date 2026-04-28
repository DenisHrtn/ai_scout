from rag.config import RAG_CANDIDATE_POOL, RAG_MAX_DISTANCE, RAG_MAX_RESULTS
from rag.retriever import VectorStoreManager

from agent.state import OverallState


def node_rag(state: OverallState) -> dict:
    stack = state.get("stack", [])
    task_summary = state.get("task_summary", "")
    query = " ".join(stack) + " " + task_summary if stack else task_summary
    if not query.strip():
        return {"relevant_cases": []}
    manager = VectorStoreManager()
    cases = manager.search_cases(
        query=query,
        k=RAG_MAX_RESULTS,
        max_distance=RAG_MAX_DISTANCE,
        candidate_k=RAG_CANDIDATE_POOL,
    )
    return {"relevant_cases": cases}
