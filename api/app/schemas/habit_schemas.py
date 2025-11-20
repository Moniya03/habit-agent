"""
Request and response schemas for Habit endpoints.
"""

from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


class HabitCreateRequest(BaseModel):
    """Request schema for creating a habit."""

    name: str = Field(..., min_length=1, max_length=100, description="Habit name")
    goal: Optional[str] = Field(None, max_length=500, description="Goal description")
    time_preference: Optional[str] = Field(None, description="Preferred time (morning/evening)")
    category: Optional[str] = Field(None, max_length=50, description="Habit category")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Morning Workout",
                "goal": "Exercise 5 days a week",
                "time_preference": "morning",
                "category": "health"
            }
        }


class HabitUpdateRequest(BaseModel):
    """Request schema for updating a habit."""

    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Habit name")
    goal: Optional[str] = Field(None, max_length=500, description="Goal description")
    time_preference: Optional[str] = Field(None, description="Preferred time")
    category: Optional[str] = Field(None, max_length=50, description="Habit category")
    is_active: Optional[bool] = Field(None, description="Whether habit is active")

    class Config:
        json_schema_extra = {
            "example": {
                "goal": "Exercise 6 days a week",
                "time_preference": "evening"
            }
        }


class HabitResponse(BaseModel):
    """Response schema for habit data."""

    id: str = Field(..., description="Habit ID")
    user_id: str = Field(..., description="User ID")
    name: str = Field(..., description="Habit name")
    goal: Optional[str] = Field(None, description="Goal description")
    time_preference: Optional[str] = Field(None, description="Preferred time")
    category: Optional[str] = Field(None, description="Habit category")
    is_active: bool = Field(..., description="Whether habit is active")
    current_streak: int = Field(default=0, description="Current consecutive days streak")
    best_streak: int = Field(default=0, description="Best streak achieved")
    total_completions: int = Field(default=0, description="Total number of completions")
    last_completed_at: Optional[datetime] = Field(None, description="Last completion date")
    created_at: datetime = Field(..., description="Creation timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439012",
                "user_id": "507f1f77bcf86cd799439011",
                "name": "Morning Workout",
                "goal": "Exercise 5 days a week",
                "time_preference": "morning",
                "category": "health",
                "is_active": True,
                "current_streak": 5,
                "best_streak": 10,
                "total_completions": 45,
                "last_completed_at": "2025-11-20T09:00:00Z",
                "created_at": "2025-11-11T10:00:00Z"
            }
        }


class HabitDetailResponse(HabitResponse):
    """Extended response schema for habit details with stats."""

    total_logs: int = Field(..., description="Total progress logs")
    completion_rate: float = Field(..., description="Completion rate (0-100)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "507f1f77bcf86cd799439012",
                "user_id": "507f1f77bcf86cd799439011",
                "name": "Morning Workout",
                "goal": "Exercise 5 days a week",
                "time_preference": "morning",
                "category": "health",
                "is_active": True,
                "current_streak": 7,
                "best_streak": 10,
                "total_completions": 45,
                "last_completed_at": "2025-11-20T09:00:00Z",
                "created_at": "2025-11-11T10:00:00Z",
                "total_logs": 30,
                "completion_rate": 85.5
            }
        }
    }
