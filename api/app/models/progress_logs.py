from datetime import datetime, date
from typing import Optional
from beanie import Document, Link
from pydantic import Field
from app.models import User,Habit


class ProgressLog(Document):
    user: Link[User]
    habit: Link[Habit]
    log_date: date = Field(default_factory=lambda: date.today())
    completed: bool
    streak: int = Field(default=0, description="Current streak for the habit")
    sentiment: Optional[str] = Field(None, description="User mood parsed by LLM")
    notes: Optional[str] = Field(None, description="Optional reflection or reason")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "progress_logs"
