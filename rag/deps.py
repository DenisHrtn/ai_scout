try:
    from langchain_chroma import Chroma
except ImportError as e:
    Chroma = None
    _chroma_error = e
else:
    _chroma_error = None

try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError as e:
    HuggingFaceEmbeddings = None
    _hf_error = e
else:
    _hf_error = None


def ensure_rag_dependencies() -> None:
    if _chroma_error is not None:
        raise ImportError(
            "Не удалось импортировать Chroma. Установите: pip install langchain-chroma chromadb"
        ) from _chroma_error
    if _hf_error is not None:
        raise ImportError(
            "Не удалось импортировать HuggingFaceEmbeddings. "
            "Установите: pip install langchain-huggingface sentence-transformers"
        ) from _hf_error
