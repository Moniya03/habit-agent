"""
Schemas for RL stats and feedback endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime


class RLStatsResponse(BaseModel):
    """Response schema for RL statistics."""
    habit_id: str
    total_interactions: int
    average_reward: float
    best_action: Optional[str]
    action_stats: Dict[str, Dict[str, float]] = Field(
        default_factory=dict,
        description="Per-action statistics: {action: {mean_reward, count, ucb_score}}"
    )
    updated_at: datetime


class FeedbackRequest(BaseModel):
    """Request schema for manual feedback (if needed)."""
    interaction_id: str = Field(..., description="Interaction ID to provide feedback for")
    reward: float = Field(..., ge=0, le=1, description="Reward value between 0 and 1")


class FeedbackResponse(BaseModel):
    """Response schema for feedback updates."""
    success: bool
    message: str
    interaction_id: str
    reward: float
