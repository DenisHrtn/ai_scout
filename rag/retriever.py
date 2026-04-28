from rag.vector_store import VectorStoreManager

__all__ = ["VectorStoreManager"]


if __name__ == "__main__":
    TEST_CASES = [
        "Разработал бэкенд на Python, FastAPI, PostgreSQL для финтеха",
        "Создал фронтенд на React и TypeScript",
        "Настроил CI/CD в Docker и Kubernetes",
    ]

    QUERY = "Нужен спец по Python и базам данных"

    print("\n" + "=" * 60)
    print("Тест RAG-модуля (ChromaDB + HuggingFace Embeddings)")
    print("=" * 60)

    try:
        manager = VectorStoreManager()
        print("\n[OK] VectorStoreManager инициализирован")
    except ImportError as e:
        print(f"\n[ОШИБКА] {e}")
        raise

    manager.add_cases(TEST_CASES)
    print(f"[OK] Добавлено {len(TEST_CASES)} кейсов")

    results = manager.search_cases(query=QUERY, k=2)
    print(f"\nЗапрос: «{QUERY}»")
    print("-" * 60)
    print("Найденные релевантные кейсы:")
    for i, case in enumerate(results, 1):
        print(f"  {i}. {case}")
    print("=" * 60 + "\n")
