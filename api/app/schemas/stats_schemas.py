"""
Request and response schemas for Analytics/Stats endpoints.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class RLStatsResponse(BaseModel):
    """Response schema for RL statistics."""

    id: str = Field(..., description="RL stats ID")
    user_id: str = Field(..., description="User ID")
    habit_id: str = Field(..., description="Habit ID")
    habit_name: str = Field(..., description="Habit name")
    total_interactions: int = Field(..., description="Total interactions")
    average_reward: float = Field(..., description="Average reward value")
    best_action: Optional[str] = Field(None, description="Best performing action")
    action_performance: Dict[str, Any] = Field(default_factory=dict, description="Performance metrics per action")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439014",
                "user_id": "507f1f77bcf86cd799439011",
                "habit_id": "507f1f77bcf86cd799439012",
                "habit_name": "Morning Workout",
                "total_interactions": 100,
                "average_reward": 0.85,
                "best_action": "morning_reminder",
                "action_performance": {
                    "morning_reminder": {"count": 50, "avg_reward": 0.90},
                    "evening_reminder": {"count": 30, "avg_reward": 0.75},
                    "motivational_quote": {"count": 20, "avg_reward": 0.85}
                },
                "updated_at": "2025-11-11T10:00:00Z"
            }
        }


class ActionPerformance(BaseModel):
    """Schema for individual action performance metrics."""

    action_name: str = Field(..., description="Action identifier")
    count: int = Field(..., description="Number of times action was taken")
    average_reward: float = Field(..., description="Average reward for this action")
    success_rate: float = Field(..., description="Success rate (0-100)")

    class Config:
        json_schema_extra = {
            "example": {
                "action_name": "morning_reminder",
                "count": 50,
                "average_reward": 0.90,
                "success_rate": 92.5
            }
        }
