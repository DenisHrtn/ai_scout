from typing import TypedDict


class AgentState(TypedDict):
    raw_text: str
    stack: list[str]
    budget: int
    task_summary: str
    is_it_developer_role: bool
    language: str


class OverallState(TypedDict):
    raw_text: str
    stack: list[str]
    budget: int
    task_summary: str
    is_it_developer_role: bool
    language: str
    is_anomaly: bool
    z_score: float
    relevant_cases: list[str]
    final_response: str


def empty_overall_state(raw_text: str) -> OverallState:
    return {
        "raw_text": raw_text,
        "stack": [],
        "budget": 0,
        "task_summary": "",
        "is_it_developer_role": False,
        "language": "ru",
        "is_anomaly": False,
        "z_score": 0.0,
        "relevant_cases": [],
        "final_response": "",
    }
