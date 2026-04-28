from pydantic import BaseModel, Field


class LeadRequest(BaseModel):
    text: str = Field(..., description="Сырой текст заявки")


LeadInput = LeadRequest


class LeadResponse(BaseModel):
    is_anomaly: bool
    budget: int
    stack: list[str]
    language: str = Field(
        default="ru",
        description="Язык ответа: ru или en (по определению языка вакансии).",
    )
    final_response: str | None
