from typing import Literal

from pydantic import BaseModel, Field


class ExtractionSchema(BaseModel):
    is_it_developer_role: bool = Field(
        description="True, если вакансия относится к IT-разработке или инженерным "
        "ролям с кодом: Backend, Frontend, Full Stack, ML, Computer Vision, NLP, "
        "Data Science, Data Engineering, DevOps, QA Automation, MLOps. False, если "
        "это маркетинг, бизнес-ассистент, личный ассистент, продажи, HR, менеджмент, "
        "контент, дизайн без кода или любая роль без разработки/инженерии.",
    )
    stack: list[str] = Field(
        description="Только технический стек: языки программирования, фреймворки, "
        "библиотеки, базы данных, DevOps-инструменты и технические направления. "
        "Примеры: Python, FastAPI, PostgreSQL, Docker, LangChain, RAG, ML, "
        "Computer Vision, Data Mining. НЕ включать должности (разработчик, "
        "питонист, senior, backend developer), названия компаний/команд, имена людей "
        "и общие soft skills. Пустой список, если технологий нет.",
    )
    budget: int = Field(
        description="Зарплата/вилка/ставка при явных маркерах оплаты. Итог ТОЛЬКО в рублях (int). "
        "Если валюта $ или USD — переведи в рубли: USD * 95. Если € или EUR — * 95. "
        "Суффикс K/k/К после числа: это тысячи (например 3,5K USD = 3.5*1000*95 = 332500). "
        "Для рублей: '200K руб' = 200000. Если зарплаты нет — 0. "
        "Запрещено брать цифры из брендов, графиков, опыта, версий, дат.",
    )
    task_summary: str = Field(
        description="Краткое описание сути задачи в 1-2 предложениях. "
        "Что конкретно нужно сделать? Пустая строка, если неясно.",
    )
    language: Literal["ru", "en"] = Field(
        default="en",
        description="Определи язык текста вакансии: "
        "если основной язык — русский, верни 'ru'; "
        "если английский или любой другой — верни 'en'.",
    )
