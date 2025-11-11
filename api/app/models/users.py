from datetime import datetime
from typing import Optional
from beanie import Document
from pydantic import Field


class User(Document):
    username: str
    email: Optional[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "users"
        indexes = [
            "username",
        ]
