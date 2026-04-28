from stats.config import DEFAULT_DB_PATH
from stats.repository import add_budget as _add_budget
from stats.repository import fetch_all_budgets
from stats.repository import init_db as _init_db
from stats.zscore import evaluate_budget_anomaly


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    _init_db(db_path)


def add_budget(budget: int, db_path: str = DEFAULT_DB_PATH) -> None:
    _add_budget(budget, db_path)


def check_anomaly(budget: int, db_path: str = DEFAULT_DB_PATH) -> dict:
    historical = fetch_all_budgets(db_path)
    return evaluate_budget_anomaly(budget, historical)


if __name__ == "__main__":
    import os

    test_db = os.path.join(os.path.dirname(__file__), "test_budgets.db")

    print("\n" + "=" * 60)
    print("Тест модуля аналитики бюджетов (Z-score)")
    print("=" * 60)

    init_db(test_db)
    print(f"\n[OK] БД инициализирована: {test_db}")

    normal_budgets = [100_000, 120_000, 110_000, 105_000, 115_000, 108_000]
    for b in normal_budgets:
        add_budget(b, db_path=test_db)
    print(f"[OK] Добавлено {len(normal_budgets)} записей: {normal_budgets}")

    normal_budget = 110_000
    result_normal = check_anomaly(normal_budget, db_path=test_db)
    print("\n" + "-" * 60)
    print(f"Проверка НОРМАЛЬНОГО бюджета: {normal_budget:,}")
    print("-" * 60)
    print(f"  Среднее (μ):    {result_normal['mean']:,.0f}")
    print(f"  Z-оценка:      {result_normal['z_score']:.2f}")
    print(f"  Аномалия:      {'Да' if result_normal['is_anomaly'] else 'Нет'}")
    assert not result_normal["is_anomaly"], "110_000 не должен быть аномалией!"

    anomaly_high = 350_000
    result_high = check_anomaly(anomaly_high, db_path=test_db)
    print("\n" + "-" * 60)
    print(f"Проверка АНОМАЛЬНО ВЫСОКОГО бюджета: {anomaly_high:,}")
    print("-" * 60)
    print(f"  Среднее (μ):    {result_high['mean']:,.0f}")
    print(f"  Z-оценка:       {result_high['z_score']:.2f}")
    print(f"  Аномалия:       {'Да' if result_high['is_anomaly'] else 'Нет'}")
    assert result_high["is_anomaly"], "350_000 должен быть аномалией!"

    anomaly_low = 10_000
    result_low = check_anomaly(anomaly_low, db_path=test_db)
    print("\n" + "-" * 60)
    print(f"Проверка АНОМАЛЬНО НИЗКОГО бюджета: {anomaly_low:,}")
    print("-" * 60)
    print(f"  Среднее (μ):    {result_low['mean']:,.0f}")
    print(f"  Z-оценка:      {result_low['z_score']:.2f}")
    print(f"  Аномалия:      {'Да' if result_low['is_anomaly'] else 'Нет'}")
    assert result_low["is_anomaly"], "10_000 должен быть аномалией!"

    print("\n" + "=" * 60)
    print("Все тесты пройдены успешно!")
    print("=" * 60 + "\n")
