from stats.analyzer import add_budget, check_anomaly, init_db

from agent.language import anomaly_message, normalize_language
from agent.state import OverallState


def node_stats(state: OverallState) -> dict:
    budget = state.get("budget", 0)
    lang = normalize_language(state.get("language", "ru"))
    init_db()
    add_budget(budget)
    result = check_anomaly(budget)
    update = {
        "is_anomaly": result["is_anomaly"],
        "z_score": result["z_score"],
    }
    if result["is_anomaly"]:
        update["final_response"] = anomaly_message(lang)
    return update
