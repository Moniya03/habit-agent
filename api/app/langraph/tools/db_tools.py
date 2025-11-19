"""
Database tools for LangGraph nodes.

These tools use Beanie's built-in methods (.get, .save, .find, etc.)
for clean, async database operations.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from beanie import PydanticObjectId, Link

from app.models import User, Habit, ProgressLog, Interaction
from app.types.rl_context import RLContext
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


async def fetch_habit_data(habit_id: str) -> Optional[Dict[str, Any]]:
    """
    Fetch habit data from database.

    Args:
        habit_id: Habit ID string

    Returns:
        Dictionary with habit data or None if not found
    """
    try:
        habit_obj_id = PydanticObjectId(habit_id)
        habit = await Habit.get(habit_obj_id)

        if not habit:
            logger.warning(f"Habit not found: {habit_id}")
            return None

        return {
            "id": str(habit.id),
            "name": habit.name,
            "goal": habit.goal,
            "category": habit.category,
            "time_preference": habit.time_preference,
            "is_active": habit.is_active,
        }
    except Exception as e:
        logger.error(f"Error fetching habit {habit_id}: {e}")
        return None


async def fetch_user_streak(user_id: str, habit_id: str) -> int:
    """
    Fetch current streak for a user's habit.

    Args:
        user_id: User ID string
        habit_id: Habit ID string

    Returns:
        Current streak count
    """
    try:
        user_obj_id = PydanticObjectId(user_id)
        habit_obj_id = PydanticObjectId(habit_id)

        # Get latest progress log
        latest_log = await ProgressLog.find(
            ProgressLog.user.id == user_obj_id,  # type: ignore
            ProgressLog.habit.id == habit_obj_id,  # type: ignore
        ).sort("-log_date").first_or_none()  # type: ignore

        streak = latest_log.streak if latest_log else 0
        logger.info(f"Current streak for user {user_id}, habit {habit_id}: {streak}")
        return streak

    except Exception as e:
        logger.error(f"Error fetching streak: {e}")
        return 0


async def store_interaction(
    user_id: str,
    habit_id: str,
    context: RLContext,
    action: str,
    initial_reward: float = 0.0
) -> Optional[str]:
    """
    Store an interaction in the database with initial reward.

    Args:
        user_id: User ID string
        habit_id: Habit ID string
        context: Parsed RL context
        action: Selected action
        initial_reward: Initial reward (default 0.0, updated later)

    Returns:
        Interaction ID string or None if failed
    """
    try:
        user_obj_id = PydanticObjectId(user_id)
        habit_obj_id = PydanticObjectId(habit_id)

        # Fetch user and habit
        user = await User.get(user_obj_id)
        habit = await Habit.get(habit_obj_id)

        if not user or not habit:
            logger.error(f"User or habit not found: user={user_id}, habit={habit_id}")
            return None

        # Create interaction (Beanie automatically handles Link creation)
        interaction = Interaction(
            user=user,  # type: ignore
            habit=habit,  # type: ignore
            context=context,
            action=action,  # type: ignore
            reward=initial_reward,
            timestamp=datetime.utcnow()
        )

        # Save to database
        await interaction.insert()

        logger.info(
            f"💾 Stored NEW interaction {interaction.id}: "
            f"action={action}, reward={initial_reward}, timestamp={interaction.timestamp}"
        )

        return str(interaction.id)

    except Exception as e:
        logger.error(f"Error storing interaction: {e}", exc_info=True)
        return None


async def update_interaction_reward(
    interaction_id: str,
    reward: float
) -> bool:
    """
    Update the reward for an existing interaction.

    Args:
        interaction_id: Interaction ID string
        reward: New reward value

    Returns:
        True if successful, False otherwise
    """
    try:
        interaction_obj_id = PydanticObjectId(interaction_id)
        interaction = await Interaction.get(interaction_obj_id)

        if not interaction:
            logger.warning(f"Interaction not found: {interaction_id}")
            return False

        # Update reward
        interaction.reward = reward
        await interaction.save()

        logger.info(f"Updated interaction {interaction_id} reward to {reward}")
        return True

    except Exception as e:
        logger.error(f"Error updating interaction reward: {e}", exc_info=True)
        return False


async def find_recent_interaction(
    user_id: str,
    habit_id: str,
    hours: int = 24
) -> Optional[Interaction]:
    """
    Find the most recent unprocessed interaction (reward=0.0) for a user-habit pair.

    Simplified logic:
    1. Query all recent interactions for this user-habit
    2. Filter for unprocessed (reward=0.0)
    3. Return the most recent one
    """
    try:
        user_obj_id = PydanticObjectId(user_id)
        habit_obj_id = PydanticObjectId(habit_id)
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)

        logger.debug(
            f"Searching for unprocessed interaction: user={user_id}, habit={habit_id}, "
            f"cutoff={cutoff_time}"
        )

        # Get recent interactions, sorted by timestamp descending (newest first)
        interactions = await Interaction.find(
            Interaction.user.id == user_obj_id,  # type: ignore
            Interaction.habit.id == habit_obj_id,  # type: ignore
            Interaction.timestamp >= cutoff_time  # type: ignore
        ).sort(-Interaction.timestamp).limit(10).to_list()  # type: ignore

        logger.debug(f"Found {len(interactions)} total recent interactions")

        # Find first unprocessed interaction (reward == 0.0)
        for interaction in interactions:
            logger.debug(
                f"Checking interaction {interaction.id}: reward={interaction.reward}, "
                f"action={interaction.action}, timestamp={interaction.timestamp}"
            )
            if interaction.reward == 0.0:
                logger.info(
                    f"✓ Found unprocessed interaction {interaction.id}: "
                    f"action={interaction.action}, timestamp={interaction.timestamp}"
                )
                return interaction

        logger.warning(
            f"✗ No unprocessed interaction found for user {user_id}, habit {habit_id} "
            f"in last {hours} hours"
        )
        return None

    except Exception as e:
        logger.error(f"Error finding recent interaction: {e}", exc_info=True)
        return None
