from typing import Literal

from pydantic import BaseModel


class ReviewResult(BaseModel):
    sentiment: Literal["Позитивний", "Нейтральний", "Негативний"]
    topic: str
    need: Literal["Донавчання", "Інформація про компанію", "Професійні новинки"]
