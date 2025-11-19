"""
Reward Service for computing and applying delayed rewards.

Workflow:
1. When progress is logged, find the most recent Interaction for that habit
2. Compute reward based on whether the habit was completed
3. Update the Interaction document with the reward using Beanie's .save()
4. Update the RL agent's in-memory statistics
5. Persist aggregated statistics to RLStats collection using Beanie methods
"""

from typing import Optional
from datetime import datetime, timedelta

from beanie import PydanticObjectId

from app.models import Interaction, ProgressLog, RLStats, User, Habit
from app.services.rl_agent import get_rl_agent
from app.langraph.tools import find_recent_interaction, update_interaction_reward
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class RewardService:
    """Service for computing and applying rewards to RL agent."""

    @staticmethod
    async def compute_and_apply_reward(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        completed: bool,
        habit_name: str
    ) -> Optional[str]:
        """
        Simple 3-step reward process:
        1. Find most recent unprocessed interaction (reward=0.0)
        2. Update interaction with reward (1.0 if completed, 0.0 if not)
        3. Update RL agent statistics

        Returns:
            Interaction ID if successful, None if no interaction found
        """
        logger.info(
            f"🎯 REWARD SERVICE: user={user_id}, habit={habit_id}, "
            f"completed={completed}, habit='{habit_name}'"
        )

        # Step 1: Find unprocessed interaction
        interaction = await find_recent_interaction(
            user_id=str(user_id),
            habit_id=str(habit_id),
            hours=24
        )

        if not interaction:
            logger.warning("❌ No unprocessed interaction found - cannot apply reward")
            return None

        # Step 2: Calculate and apply reward
        reward = 1.0 if completed else 0.0

        logger.info(
            f"📝 Updating interaction {interaction.id}: "
            f"action={interaction.action}, reward={reward}"
        )

        interaction.reward = reward
        await interaction.save()

        # Step 3: Update RL agent
        try:
            agent = get_rl_agent()
            agent.update(
                context=interaction.context,
                action=interaction.action,
                reward=reward
            )
            await agent.save_to_db(user_id, habit_id, habit_name)

            logger.info(f"✅ Reward applied successfully! interaction={interaction.id}, reward={reward}")
        except Exception as e:
            logger.error(f"Failed to update RL agent: {e}", exc_info=True)
            # Don't fail the whole operation - interaction is already saved

        return str(interaction.id)

    @staticmethod
    async def get_stats_for_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId
    ) -> Optional[RLStats]:
        """
        Get RL statistics for a specific user-habit pair.

        Args:
            user_id: User ID
            habit_id: Habit ID

        Returns:
            RLStats document if found, None otherwise
        """
        rl_stat = await RLStats.find_one(
            RLStats.user.ref.id == user_id,
            RLStats.habit.ref.id == habit_id
        )

        return rl_stat

    @staticmethod
    async def get_all_interactions_for_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        limit: int = 50
    ) -> list[Interaction]:
        """
        Get all interactions for a habit.

        Args:
            user_id: User ID
            habit_id: Habit ID
            limit: Maximum number of interactions to return

        Returns:
            List of Interaction documents
        """
        interactions = await Interaction.find(
            Interaction.user.id == user_id,  # type: ignore
            Interaction.habit.id == habit_id  # type: ignore
        ).sort(-Interaction.timestamp).limit(limit).to_list()  # type: ignore

        return interactions

    @staticmethod
    async def manual_feedback(
        interaction_id: str,
        reward: float
    ) -> bool:
        """
        Manually provide feedback for an interaction.
        Useful for testing or manual corrections.

        Args:
            interaction_id: Interaction ID
            reward: Reward value (0.0 to 1.0)

        Returns:
            True if successful, False otherwise
        """
        try:
            interaction = await Interaction.get(PydanticObjectId(interaction_id))

            if not interaction:
                logger.error(f"Interaction {interaction_id} not found")
                return False

            # Update interaction
            old_reward = interaction.reward
            interaction.reward = reward
            await interaction.save()

            # Update RL agent
            agent = get_rl_agent()

            # If this was already processed, we need to "undo" the old reward
            # For simplicity, we'll just apply the new one
            # (proper implementation might need more sophisticated handling)
            agent.update(
                context=interaction.context,
                action=interaction.action,
                reward=reward
            )

            # Save to DB
            user_id = interaction.user.ref.id
            habit_id = interaction.habit.ref.id
            habit = await Habit.get(habit_id)

            if habit:
                await agent.save_to_db(user_id, habit_id, habit.name)

            logger.info(
                f"Manual feedback applied: interaction={interaction_id}, "
                f"old_reward={old_reward}, new_reward={reward}"
            )

            return True

        except Exception as e:
            logger.error(f"Error applying manual feedback: {e}")
            return False


# Singleton instance
_reward_service: Optional[RewardService] = None


def get_reward_service() -> RewardService:
    """Get or create the reward service instance."""
    global _reward_service
    if _reward_service is None:
        _reward_service = RewardService()
    return _reward_service
