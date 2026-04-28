import numpy as np
from scipy.stats import poisson

MIN_REASONABLE_BUDGET = 15_000
MAX_REASONABLE_BUDGET = 2_000_000
BASELINE_BUDGETS = [80_000, 100_000, 120_000, 150_000, 180_000, 220_000, 300_000]
LOG_Z_THRESHOLD = 2.0
POISSON_SCALE = 1_000
POISSON_PROBABILITY_THRESHOLD = 1e-5


def evaluate_budget_anomaly(budget: int, historical_values: list[int]) -> dict:
    if budget == 0:
        return {
            "is_anomaly": False,
            "z_score": 0.0,
            "mean": 0.0,
            "votes": 0,
            "iqr_anomaly": False,
            "z_anomaly": False,
            "poisson_anomaly": False,
            "poisson_probability": 1.0,
        }

    if budget < MIN_REASONABLE_BUDGET or budget > MAX_REASONABLE_BUDGET:
        return {
            "is_anomaly": True,
            "z_score": float("inf"),
            "mean": 0.0,
            "votes": 3,
            "iqr_anomaly": True,
            "z_anomaly": True,
            "poisson_anomaly": True,
            "poisson_probability": 0.0,
        }

    positive_history = [value for value in historical_values if value > 0]
    if len(positive_history) < 3:
        positive_history = BASELINE_BUDGETS.copy()

    budgets = np.array(positive_history, dtype=float)
    mean = float(np.mean(budgets))

    q1 = float(np.percentile(budgets, 25))
    q3 = float(np.percentile(budgets, 75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    iqr_anomaly = bool(budget < lower_bound or budget > upper_bound)

    log_budget = float(np.log(budget))
    log_hist = np.log(budgets)
    log_mean = float(np.mean(log_hist))
    log_std = float(np.std(log_hist))
    if log_std == 0:
        z_score = 0.0
        z_anomaly = False
    else:
        z_score = float((log_budget - log_mean) / log_std)
        z_anomaly = bool(abs(z_score) > LOG_Z_THRESHOLD)

    k = int(round(budget / POISSON_SCALE))
    lambda_val = max(float(mean / POISSON_SCALE), 1e-9)
    poisson_probability = float(poisson.pmf(k, lambda_val))
    poisson_anomaly = bool(poisson_probability < POISSON_PROBABILITY_THRESHOLD)

    votes = int(iqr_anomaly) + int(z_anomaly) + int(poisson_anomaly)
    is_anomaly = votes >= 2

    return {
        "is_anomaly": is_anomaly,
        "z_score": z_score,
        "mean": mean,
        "votes": votes,
        "iqr_anomaly": iqr_anomaly,
        "iqr_lower_bound": lower_bound,
        "iqr_upper_bound": upper_bound,
        "z_anomaly": z_anomaly,
        "poisson_anomaly": poisson_anomaly,
        "poisson_probability": poisson_probability,
    }
