from datetime import datetime
from typing import Optional
from beanie import Document, Link
from pydantic import Field

from app.models import User,Habit


class RLStats(Document):
    user: Link[User]
    habit: Link[Habit]
    total_interactions: int
    average_reward: float
    best_action: Optional[str]
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "rl_stats"
