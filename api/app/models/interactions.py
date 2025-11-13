from datetime import datetime
from typing import Literal
from beanie import Document, Link
from pydantic import Field

from app.models import User, Habit
from app.types.rl_context import RLContext

# All possible RL actions
RLAction = Literal[
    "send_reminder",
    "send_tip",
    "send_quote",
    "send_celebration",
    "send_reflection_question",
    "reduce_load",
    "switch_to_easy_variant",
    "stay_silent",
    "show_dashboard_notification",
    "schedule_future_reminder"
]


class Interaction(Document):
    """
    Records each interaction between the user and the RL agent.
    Stores context, chosen action, and reward (computed later when progress is logged).
    """
    user: Link[User]
    habit: Link[Habit]
    context: RLContext = Field(..., description="Parsed structured context from user message")
    action: RLAction = Field(..., description="Action chosen by RL agent")
    reward: float = Field(default=0.0, description="Numeric reward (0-1, computed after progress log)")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "interactions"

