from agent.state import OverallState


def route_after_extract(state: OverallState) -> str:
    if not state.get("is_it_developer_role", False):
        return "__end__"
    return "stats"


def route_after_stats(state: OverallState) -> str:
    if state.get("is_anomaly", False):
        return "__end__"
    return "rag"
