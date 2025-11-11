from pydantic import BaseModel
from typing import Optional


class RLContext(BaseModel):
    habit_name: str
    sentiment: Optional[str]
    time_of_day: Optional[str]
    streak: Optional[int]
