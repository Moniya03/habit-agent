from pydantic import BaseModel, Field
from typing import Optional


class RLContext(BaseModel):
    """
    Structured context for RL agent decision-making.
    Extracted from user messages via LangGraph pipeline.
    """
    habit_name: str = Field(..., description="Name of the habit being discussed")
    sentiment: str = Field(default="neutral", description="User's emotional tone: positive, negative, neutral, frustrated, motivated")
    intent: str = Field(default="check_in", description="User's intent: check_in, seek_help, report_progress, ask_question, celebrate")
    time_of_day: str = Field(default="unknown", description="Time context: morning, afternoon, evening, night, unknown")
    streak: int = Field(default=0, ge=0, description="Current streak count for the habit")
