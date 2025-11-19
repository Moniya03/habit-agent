"""
State definition for the RL Agent workflow.

This state is passed through all nodes in the LangGraph pipeline.
"""

from typing import Optional, Dict, Any, Literal
from typing_extensions import TypedDict

from app.types.rl_context import RLContext


class RLAgentState(TypedDict, total=False):
    """
    State for the Habit RL Agent graph workflow.

    Flow:
    1. Input: user_id, habit_id, message
    2. Parse context from message
    3. Fetch habit & user data
    4. Select RL action
    5. Execute action & generate response
    6. Store interaction
    7. Output: action, message, interaction_id
    """
    # Input fields
    user_id: str
    habit_id: str
    message: str

    # Parsed context
    context: Optional[RLContext]

    # Fetched data
    habit_name: Optional[str]
    current_streak: int

    # RL decision
    selected_action: Optional[str]

    # Generated output
    generated_message: Optional[str]

    # Stored interaction
    interaction_id: Optional[str]

    # Error handling
    error: Optional[str]

    # Metadata
    metadata: Dict[str, Any]
