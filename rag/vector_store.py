import hashlib
from pathlib import Path

from rag.config import (
    DEFAULT_COLLECTION,
    DEFAULT_PERSIST_DIR,
    EMBEDDING_MODEL,
    RAG_CANDIDATE_POOL,
    RAG_MAX_DISTANCE,
    RAG_MAX_RESULTS,
)
from rag.deps import Chroma, HuggingFaceEmbeddings, ensure_rag_dependencies


def _content_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


class VectorStoreManager:
    def __init__(
        self,
        persist_directory: str = DEFAULT_PERSIST_DIR,
        collection_name: str = DEFAULT_COLLECTION,
    ) -> None:
        ensure_rag_dependencies()

        Path(persist_directory).mkdir(parents=True, exist_ok=True)

        self._embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
        )
        self._vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=self._embeddings,
            persist_directory=persist_directory,
        )

    def add_cases(self, cases: list[str]) -> None:
        if not cases:
            return

        ids = [_content_id(text) for text in cases]
        self._vector_store.add_texts(texts=cases, ids=ids)

    def search_cases(
        self,
        query: str,
        k: int = RAG_MAX_RESULTS,
        *,
        max_distance: float = RAG_MAX_DISTANCE,
        candidate_k: int = RAG_CANDIDATE_POOL,
    ) -> list[str]:
        if not query.strip():
            return []
        results = self._vector_store.similarity_search_with_score(
            query=query, k=candidate_k
        )
        accepted: list[str] = []
        for doc, distance in results:
            if float(distance) <= max_distance:
                accepted.append(doc.page_content)
            if len(accepted) >= k:
                break
        return accepted
