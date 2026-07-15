from typing import Literal

from pydantic import BaseModel, Field

SupportedLanguage = Literal["en", "sv", "fi"]


class FormatRequest(BaseModel):
    text: str = Field(..., min_length=1)
    language: SupportedLanguage


class FormatResponse(BaseModel):
    formatted_text: str


class FormatMetaResponse(BaseModel):
    formatted_text: str
    meta: dict[str, int | str]


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    model_ready: bool
    model: str
