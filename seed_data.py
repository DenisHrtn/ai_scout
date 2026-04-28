import random
import sqlite3
from pathlib import Path

from rag.retriever import VectorStoreManager


def seed_budgets(db_path: str = "n8n_data/budgets.db") -> int:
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
        conn.execute("DELETE FROM history")

        budgets = [random.randrange(80_000, 300_000, 5_000) for _ in range(30)]
        conn.executemany(
            "INSERT INTO history (budget) VALUES (?)",
            [(b,) for b in budgets],
        )
        conn.commit()

    return len(budgets)


def seed_cases() -> int:
    cases = [
        (
            "Разработка и сопровождение бэкенда маркетплейса на Python 3.11, FastAPI и "
            "PostgreSQL 15: REST API, миграции Alembic, JWT-авторизация, фоновые задачи "
            "через Celery/Redis. Контейнеризация в Docker, деплой через docker-compose. "
            "Нагрузка до нескольких тысяч RPS, оптимизация запросов и индексов."
        ),
        (
            "Создание Telegram-ботов с интеграцией AI: диалог на базе LLM (Ollama/LangChain), "
            "RAG по внутренней базе знаний (ChromaDB), оркестрация сценариев в n8n "
            "(вебхуки, HTTP Request к микросервисам). Обработка медиа, rate limiting, "
            "логирование и мониторинг ошибок."
        ),
        (
            "Парсинг и агрегация данных с площадок: Python, Scrapy для массового сбора, "
            "Selenium для динамических страниц и капчи, постобработка в pandas, "
            "сохранение в PostgreSQL и выгрузка отчётов. Расписание через cron/APScheduler, "
            "устойчивость к блокировкам и ретраи."
        ),
        (
            "Фронтенд админ-панели на React 18 и TypeScript: MUI/Ant Design, React Query, "
            "формы с валидацией, таблицы с фильтрами и пагинацией. Интеграция с REST API "
            "бэкенда, роли и доступы на уровне UI."
        ),
        (
            "Full stack: SPA на React + TypeScript, бэкенд на Node.js (NestJS) или Python "
            "(FastAPI), общая схема API в OpenAPI. CI/CD в GitHub Actions, хостинг во "
            "frontend — статика/CDN, API за reverse proxy. Единый стиль кода и code review."
        ),
    ]

    manager = VectorStoreManager()
    manager.add_cases(cases)
    return len(cases)


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AI-Скаут — наполнение баз начальными данными (seed)")
    print("=" * 60)

    n_budgets = seed_budgets()
    print(f"\n  ✓ SQLite (матстат): добавлено {n_budgets} записей в n8n_data/budgets.db")
    print("    Таблица history очищена перед вставкой (идемпотентный перезапуск).")

    n_cases = seed_cases()
    print(f"\n  ✓ ChromaDB (RAG): загружено {n_cases} кейсов в n8n_data/chroma_db")
    print("    Векторы посчитаны через HuggingFace (первый запуск может занять время).")

    print("\n" + "=" * 60)
    print("  Готово. Матстат и RAG могут использовать историю и кейсы.")
    print("=" * 60 + "\n")
