from datetime import datetime
from typing import Optional, Dict, Any
from beanie import Document, Link
from pydantic import Field

from app.models import User, Habit


class RLStats(Document):
    """
    Aggregated statistics for RL agent performance per user-habit pair.
    Used to bootstrap agent on startup and track overall performance.
    """
    user: Link[User]
    habit: Link[Habit]
    total_interactions: int = Field(default=0, description="Total number of interactions")
    average_reward: float = Field(default=0.0, description="Overall average reward")
    best_action: Optional[str] = Field(None, description="Action with highest mean reward")

    # Store per-action statistics as JSON
    action_stats: Dict[str, Any] = Field(
        default_factory=dict,
        description="Per-action stats: {action: {mean_reward: float, count: int}}"
    )

    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "rl_stats"

