import re
from typing import Literal

LanguageCode = Literal["ru", "en"]


def detect_language_quick(text: str) -> LanguageCode:
    if not text or not text.strip():
        return "ru"
    letters = re.findall(r"[\w]", text, flags=re.UNICODE)
    if not letters:
        return "en"
    cyrillic = sum(1 for c in text if "\u0400" <= c <= "\u04ff")
    latin = sum(1 for c in text if "a" <= c.lower() <= "z")
    if cyrillic >= latin:
        return "ru"
    return "en"


def normalize_language(value: object) -> LanguageCode:
    if isinstance(value, str) and value.strip().lower() == "ru":
        return "ru"
    return "en"


def invalid_lead_message(lang: LanguageCode) -> str:
    if lang == "ru":
        return (
            "Ошибка: Введенный текст слишком короткий или не похож на вакансию. "
            "Пожалуйста, пришлите полное описание."
        )
    return (
        "Error: The text is too short or doesn't look like a job posting. "
        "Please send a full description."
    )


def non_profile_message(lang: LanguageCode) -> str:
    if lang == "ru":
        return "Пропущено: вакансия не по профилю."
    return "Skipped: vacancy is outside our IT engineering profile."


def anomaly_message(lang: LanguageCode) -> str:
    if lang == "ru":
        return "АНОМАЛИЯ: Отклик не сгенерирован"
    return "ANOMALY: Response was not generated (budget anomaly)."


def strict_rag_no_knowledge_message(lang: LanguageCode) -> str:
    if lang == "ru":
        return "Пропущено: в базе знаний нет релевантного опыта для этой задачи."
    return (
        "Skipped: there is no relevant experience in the knowledge base for this task."
    )
