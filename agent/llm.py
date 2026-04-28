from langchain_ollama import ChatOllama

from agent.config import (
    EXTRACTOR_TEMPERATURE,
    GENERATOR_TEMPERATURE,
    MODEL_NAME,
    OLLAMA_BASE_URL,
)
from agent.schemas import ExtractionSchema


def build_extractor_chain():
    return ChatOllama(
        model=MODEL_NAME,
        temperature=EXTRACTOR_TEMPERATURE,
        base_url=OLLAMA_BASE_URL,
    ).with_structured_output(ExtractionSchema)


def build_generator_llm() -> ChatOllama:
    return ChatOllama(
        model=MODEL_NAME,
        temperature=GENERATOR_TEMPERATURE,
        base_url=OLLAMA_BASE_URL,
    )


_EXTRACTOR_CHAIN = build_extractor_chain()


def get_extractor_chain():
    return _EXTRACTOR_CHAIN
