"""
Request and response schemas for Progress Log endpoints.
"""

from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime, date


class ProgressLogCreateRequest(BaseModel):
    """Request schema for logging progress."""

    habit_id: str = Field(..., description="Habit ID")
    completed: bool = Field(..., description="Whether habit was completed")
    log_date: Optional[date] = Field(None, description="Date of log (default: today)")
    sentiment: Optional[str] = Field(None, max_length=50, description="User sentiment/mood")
    notes: Optional[str] = Field(None, max_length=1000, description="Optional notes")

    class Config:
        json_schema_extra = {
            "example": {
                "habit_id": "507f1f77bcf86cd799439012",
                "completed": True,
                "log_date": "2025-11-11",
                "sentiment": "motivated",
                "notes": "Great workout session!"
            }
        }


class ProgressLogUpdateRequest(BaseModel):
    """Request schema for updating a progress log."""

    completed: Optional[bool] = Field(None, description="Whether habit was completed")
    log_date: Optional[date] = Field(None, description="Date of log")
    sentiment: Optional[str] = Field(None, max_length=50, description="User sentiment/mood")
    notes: Optional[str] = Field(None, max_length=1000, description="Optional notes")

    class Config:
        json_schema_extra = {
            "example": {
                "completed": True,
                "sentiment": "very motivated",
                "notes": "Updated notes!"
            }
        }


class ProgressLogResponse(BaseModel):
    """Response schema for progress log data."""

    id: str = Field(..., description="Progress log ID")
    user_id: str = Field(..., description="User ID")
    habit_id: str = Field(..., description="Habit ID")
    log_date: date = Field(..., description="Date of the log")
    completed: bool = Field(..., description="Whether habit was completed")
    streak: int = Field(..., description="Streak count at time of log")
    sentiment: Optional[str] = Field(None, description="User sentiment")
    notes: Optional[str] = Field(None, description="Notes")
    created_at: datetime = Field(..., description="Creation timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439013",
                "user_id": "507f1f77bcf86cd799439011",
                "habit_id": "507f1f77bcf86cd799439012",
                "log_date": "2025-11-11",
                "completed": True,
                "streak": 7,
                "sentiment": "motivated",
                "notes": "Great workout session!",
                "created_at": "2025-11-11T10:00:00Z"
            }
        }


class HabitProgressResponse(BaseModel):
    """Response schema for habit progress summary."""

    habit_id: str = Field(..., description="Habit ID")
    habit_name: str = Field(..., description="Habit name")
    current_streak: int = Field(..., description="Current streak")
    longest_streak: int = Field(..., description="Longest streak achieved")
    total_logs: int = Field(..., description="Total number of logs")
    completed_count: int = Field(..., description="Number of completed logs")
    completion_rate: float = Field(..., description="Completion rate (0-100)")
    recent_logs: list[ProgressLogResponse] = Field(..., description="Recent progress logs")

    class Config:
        json_schema_extra = {
            "example": {
                "habit_id": "507f1f77bcf86cd799439012",
                "habit_name": "Morning Workout",
                "current_streak": 7,
                "longest_streak": 15,
                "total_logs": 30,
                "completed_count": 25,
                "completion_rate": 83.33,
                "recent_logs": []
            }
        }
