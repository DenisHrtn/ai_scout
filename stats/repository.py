import sqlite3
from pathlib import Path

from stats.config import DEFAULT_DB_PATH


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                budget INTEGER NOT NULL
            )
            """
        )


def add_budget(budget: int, db_path: str = DEFAULT_DB_PATH) -> None:
    if budget <= 0:
        return

    with sqlite3.connect(db_path) as conn:
        conn.execute("INSERT INTO history (budget) VALUES (?)", (budget,))


def fetch_all_budgets(db_path: str = DEFAULT_DB_PATH) -> list[int]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute("SELECT budget FROM history")
        return [row[0] for row in cursor.fetchall()]
