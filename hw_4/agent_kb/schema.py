from typing import Literal

from pydantic import BaseModel


class Step(BaseModel):
    thought: str
    action: Literal["search_kb", "read_article", "report_gap", "finish"]
    argument: str
