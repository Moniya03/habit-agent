from datetime import datetime
from typing import  Literal
from beanie import Document, Link
from pydantic import Field

from app.models import User,Habit
from app.types.rl_context import RLContext

class Interaction(Document):
    user: Link[User]
    habit: Link[Habit]
    context: RLContext = Field(..., description="Parsed structured context from user message")
    action: Literal["send_reminder", "send_quote", "send_tip", "stay_silent"]
    reward: float = Field(..., description="Numeric reward (1 for success, 0 for fail)")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "interactions"
