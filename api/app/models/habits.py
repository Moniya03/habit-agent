from datetime import datetime
from typing import Optional
from beanie import Document, Link
from pydantic import Field
from app.models.users import User

class Habit(Document):
    user: Link[User]
    name: str = Field(..., description="Name of the habit (e.g., 'gym')")
    goal: Optional[str] = Field(None, description="Goal description (e.g., '5 days/week')")
    time_preference: Optional[str] = Field(None, description="Preferred time (morning/evening)")
    category: Optional[str] = Field(None, description="Category like health, learning, etc.")
    is_active: bool = Field(default=True)
    current_streak: int = Field(default=0, description="Current consecutive days streak")
    best_streak: int = Field(default=0, description="Best streak achieved")
    total_completions: int = Field(default=0, description="Total number of completions")
    last_completed_at: Optional[datetime] = Field(None, description="Last completion date")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "habits"
